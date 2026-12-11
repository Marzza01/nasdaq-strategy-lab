"""First B-2026 incremental observer. Finalized bars only; no broker or orders."""
from datetime import date,datetime,timedelta
from collections import Counter
import re
from fede_2026_opportunity_ledger_review import bounds,clock,ident
from fede_2026_bound_context_review import digest
from fede_b2026_bracket_replay import Bar
from fede_2026_frozen_synthetic_cohort import minute_bars
from fede_historical_geometry import events
from fede_historical_context import liquidity,zones,snapshot

SCHEMA="fede_observer_v1"
FIELDS={"start","received_at","open_ticks","high_ticks","low_ticks","close_ticks","volume","feed_id","contract"}
class Observer:
    def __init__(self,*,day,session,feed_id,contract,input_kind):
        if type(day) is not date:raise ValueError("Civil NY date required")
        if not isinstance(contract,str) or not re.fullmatch(r"MNQ[HMUZ][0-9]{4}",contract):
            raise ValueError("Explicit dated MNQ contract required")
        if input_kind not in ("synthetic_test","offline_replay","external_unverified"):raise ValueError("Explicit input provenance required")
        self.start,self.end=bounds(day,session)
        self.prefix_start=self.start-timedelta(minutes=120)
        self.config=dict(schema=SCHEMA,day=day.isoformat(),session=session,feed_id=ident(feed_id),
            contract=contract,input_kind=input_kind,prefix_start=self.prefix_start.isoformat(),
            start=self.start.isoformat(),end=self.end.isoformat(),cadences=[30,60])
        self.config_sha256=digest(self.config);self.rows=[];self.bars=[];self.last_received=None;self.halted=False
    def ingest(self,row):
        if self.halted:raise ValueError("Observer halted; reconcile and restart from verified prefix")
        try:return self._ingest(row)
        except Exception:
            self.halted=True;raise
    def _ingest(self,row):
        if not isinstance(row,dict) or set(row)!=FIELDS:raise ValueError("Exact finalized bar fields required")
        if row["feed_id"]!=self.config["feed_id"] or row["contract"]!=self.config["contract"]:raise ValueError("Feed or contract mismatch")
        t=clock(row["start"]);received=clock(row["received_at"]);cut=t+timedelta(seconds=30)
        expected=self.prefix_start+timedelta(seconds=30*len(self.rows))
        if t!=expected or cut>self.end:raise ValueError("Duplicate, gap, reversed bar or session end")
        if received<cut or self.last_received is not None and received<self.last_received:raise ValueError("Premature or reversed receipt")
        o,h,l,c,v=[row[k] for k in ("open_ticks","high_ticks","low_ticks","close_ticks","volume")]
        if any(type(x) is not int for x in (o,h,l,c,v)) or min(o,h,l,c,v)<=0 or not l<=min(o,c)<=max(o,c)<=h:raise ValueError("Invalid tick OHLCV")
        normalized=dict(row,start=t.isoformat(),received_at=received.isoformat())
        bars=self.bars+[Bar(t,o/4,h/4,l/4,c/4)]
        outputs=[]
        # Recompute only available prefixes, never full future session. Bounded to 420 half-bars.
        if self.start<=cut<self.end:
            for sec,series in ((30,bars),(60,minute_bars(bars[:len(bars)//2*2]))):
                if sec==60 and cut.second:continue
                ev=events(series,sec);i=len(series)-1
                new=[r for r in ev if r["index"]==i]
                gaps={r["reference_index"]:r for r in ev if r["kind"]=="fvg_formed"}
                grouped={}
                for e in new:
                    if e["kind"] in ("ifvg_first_wick","ifvg_first_strict_close"):
                        grouped.setdefault((e["reference_index"],e["side"]),[]).append(e["kind"])
                refs=liquidity(series,ev);pois=zones(series,sec)
                cases=[]
                for (idx,side),comparators in sorted(grouped.items()):
                    g=gaps[idx];identity=dict(config_sha256=self.config_sha256,cadence=sec,cut=cut.isoformat(),
                        gap_formed_at=g["available_at"],side=side,gap_index=idx)
                    cases.append(dict(identity=identity,record_id=digest(identity),comparators=sorted(comparators),
                        gap=g,context=snapshot(series,i,side,refs,pois),model_review_scope=["M3"] if sec==30 else ["M1","M2"],
                        selected_model=None,source_opportunity=None,review_state="abstain_or_review"))
                outputs.append(dict(cadence=sec,completed_bars=len(series),new_geometry=new,
                    geometry_counts=dict(Counter(e["kind"] for e in ev)),candidate_geometry=cases))
        payload=dict(config_sha256=self.config_sha256,input_kind=self.config["input_kind"],cut=cut.isoformat(),
            received_at=received.isoformat(),receipt_delay_seconds=(received-cut).total_seconds(),
            prefix_sha256=digest(self.rows+[normalized]),phase="preparation" if cut<self.start else "session_end" if cut==self.end else "observing",
            observations=outputs,source_fidelity_certified=False,feed_authenticated=False,live_feed_connected=False,
            execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
        result=dict(payload=payload,payload_sha256=digest(payload))
        self.rows.append(normalized);self.bars=bars;self.last_received=received
        return result
