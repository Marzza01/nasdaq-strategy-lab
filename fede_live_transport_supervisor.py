"""Bounded observer transport supervisor, provider-neutral, no broker/order API.

Transport contract (not an implementation): connect() returns feed/contract,
fetch(start,end) returns finalized close-stamped bars for intervals [start,end) without
received_at, receive(timeout_seconds) returns one such bar or None.
All methods must honor bounded I/O in a concrete adapter. OSError denotes loss
of transport. Only local clock supplies receipt times. Identity is declared,
not authenticated. The caller invokes step periodically; no daemon is started.
"""
from datetime import date,timedelta
from fede_live_market_calendar import review
from fede_2026_opportunity_ledger_review import clock,ident

class TransportIntegrityError(ValueError):
    """Provider adapter reports a nonrecoverable integrity or permission fault."""

class Supervisor:
    def __init__(self,store,transport,*,now,max_lag_seconds=5,timeout_seconds=2):
        if type(max_lag_seconds) is not int or max_lag_seconds<0 or type(timeout_seconds) is not int or timeout_seconds<1:
            raise ValueError("Explicit integer lag/timeout required")
        self.store=store;self.transport=transport;self.now=now
        self.lag=max_lag_seconds;self.timeout=timeout_seconds;self.connected=False;self.last_clock=None
    def _time(self):
        t=clock(self.now())
        if self.last_clock is not None and t<self.last_clock:raise ValueError("Receiver clock moved backward")
        self.last_clock=t;return t
    def _connect(self):
        c=self.store.observer.config
        result=self.transport.connect()
        if result!={k:c[k] for k in ("feed_id","contract")}:
            self.store.halt_transport("invalid_platform_message")
            raise ValueError("Transport identity mismatch")
        self.connected=True
    def _stamp(self,raw,t):
        if not isinstance(raw,dict) or "received_at" in raw:
            raise ValueError("Transport must not supply local receipt clock")
        return dict(raw,received_at=t.isoformat())
    def _halt(self,reason):
        self.connected=False;self.store.halt_transport(reason)
    def step(self):
        s=self.store
        try:
            now=self._time()
            if s.poisoned:return {"status":"restart_required"}
            c=s.observer.config
            if c["input_kind"]=="external_unverified":
                calendar=review(date.fromisoformat(c["day"]),c["session"],c["contract"])
                if not calendar["calendar_permits_observation"]:
                    self.connected=False
                    return {"status":"calendar_blocked","calendar":calendar}
                if now<s.observer.prefix_start:
                    return {"status":"awaiting_session_prefix","calendar":calendar}
                if now>=s.observer.end and s.count==0:
                    return {"status":"session_ended_without_capture","calendar":calendar}
            if s.halt and s.halt not in ("transport:disconnected","transport:stale_data"):
                return {"status":"manual_reconciliation_required"}
            if not s.halt:
                health=s.check_health(now=now,max_lag_seconds=self.lag)
                if health=="complete":return {"status":"complete"}
                if health=="halted":self.connected=False
            if not self.connected:self._connect()
            if s.halt:
                start=s.observer.prefix_start+timedelta(seconds=30*s.count)
                requested=min(now.replace(second=now.second//30*30,microsecond=0),s.observer.end)
                if requested<start:return {"status":"awaiting_recovery_clock"}
                data=self.transport.fetch(start,requested) if requested>start else []
                observed=self._time()
                end=min(observed.replace(second=observed.second//30*30,microsecond=0),s.observer.end)
                # If another interval closed while fetching, do not falsely clear halt.
                if end!=requested:return {"status":"recovery_window_advanced"}
                if not isinstance(data,list):raise ValueError("Invalid recovery batch")
                required=(requested-start)//timedelta(seconds=30)
                if len(data)<required:
                    # The producer may still be loading history. Keep the durable halt.
                    # No partial batch is committed and no receipt is fabricated.
                    return {"status":"awaiting_backfill","required_bars":required,"available_bars":len(data)}
                result=s.recover([self._stamp(x,observed) for x in data],now=observed,evidence_ref="transport_backfill_declared")
                return {"status":"recovered","recovery":result}
            raw=self.transport.receive(self.timeout)
            observed=self._time()
            if s.check_health(now=observed,max_lag_seconds=self.lag)=="halted":
                self.connected=False;return {"status":"stale_data"}
            if raw is None:return {"status":"awaiting_bar"}
            result=s.ingest_platform(self._stamp(raw,observed))
            return {"status":result["status"],"observation":result["output"]}
        except TransportIntegrityError:
            self._halt("invalid_platform_message");raise
        except OSError:
            self._halt("disconnected");return {"status":"disconnected"}
        except (ValueError,TypeError,KeyError,AttributeError):
            # A failed backfill remains durably halted; fresh malformed messages halt.
            if s.halt is None and not s.poisoned:self._halt("invalid_platform_message")
            self.connected=False
            raise
