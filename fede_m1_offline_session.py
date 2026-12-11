"""Chronological offline research budget and complete archive-session replay."""
from collections import Counter
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_2026_bound_context_review import digest
from fede_2026_source_schedule import NY,review_source_schedule
from fede_2026_model_review_contract import htf_history_ranges
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous
from fede_historical_tapes import PUBLIC as MANIFEST,PRIVATE as TAPES,KIND
from fede_historical_geometry import restore
from fede_validation_coverage import PUBLIC as COVERAGE
from fede_live_observer import Observer
from fede_b2026_bracket_replay import ticks
from fede_m1_offline_bracket import run,economics,SPEC_SHA256,FLAGS
from fede_m1_offline_policy import POLICY

MIN=timedelta(minutes=1)
PUBLIC=ROOT/"reports/fede_m1_offline_session_section314_2026-12-11.json"
BUDGET_SPEC=dict(version="M1_SESSION_RESEARCH_V1",bracket_sha256=SPEC_SHA256,
    date_scope="NY_civil_date",modes=["one_daily","one_each_session"],
    consumed="simulated_filled_position_regardless_of_exit",equity="fixed_declared_per_position",
    coverage="only_supplied_verified_archive_windows",source_rule_confirmed=False)

class ResearchBudget:
    def __init__(self,mode):
        if mode not in BUDGET_SPEC["modes"]:raise ValueError("Explicit research budget mode required")
        self.mode=mode;self.used=set();self.last_cut=None
    def step(self,cut,simulate):
        if cut.utcoffset() is None:raise ValueError("Aware decision required")
        if self.last_cut is not None and cut<=self.last_cut:raise ValueError("Non-increasing decision clock")
        s=review_source_schedule(cut)
        if s["phase"]!="operating_window":raise ValueError("Outside research session")
        key=(s["ny_calendar_date"],None if self.mode=="one_daily" else s["source_window"])
        if key in self.used:r=dict(status="budget_consumed",**FLAGS)
        else:
            r=simulate()
            if any(r.get(k) is not False for k in FLAGS):raise ValueError("Unexpected authorization")
            if r["status"]=="offline_bracket_scenario":
                if r["scenario"]["status"]!="simulated_bracket_scenario_only":raise ValueError("Unexpected fill status")
                if datetime.fromisoformat(r["scenario"]["entry_bar_start"])!=cut:raise ValueError("Scenario entry mismatch")
                self.used.add(key)
        self.last_cut=cut
        return r

def history_for(o,raw,days):
    rows=[]
    for a,b in htf_history_ranges(o.prefix_start,days):
        part=contiguous(raw,a,(b-a)//MIN)
        if part is None:return None
        rows.extend([[r["timestamp"].isoformat(),*[ticks(r[k]) for k in ("open","high","low","close")]] for r in part])
    hp=dict(config_sha256=o.config_sha256,input_kind="offline_replay",feed_id=o.config["feed_id"],
        contract=o.config["contract"],provenance="continuous_archive_unverified_contract",
        available_at=o.prefix_start.isoformat(),prefix_start=o.prefix_start.isoformat(),
        nominal_prior_weekdays=days,minutes=rows)
    return dict(payload=hp,payload_sha256=digest(hp))

def replay_window(t,*,raw,contract,budget,days,terms):
    o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",
        contract=contract,input_kind="offline_replay")
    if (o.prefix_start,o.start,o.end)!=(t.prefix_start,t.start,t.end):raise ValueError("Window identity mismatch")
    history=history_for(o,raw,days)
    if history is None:return dict(day=t.day.isoformat(),session=t.session,status="missing_history",**FLAGS)
    counts=Counter();reasons=Counter();reviewed=[];net=[]
    for i,(b,v) in enumerate(zip(t.half,t.volume_half)):
        cut=b.start+timedelta(seconds=30)
        out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=contract,
            **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
        candidates=[c for x in out["payload"]["observations"] if x["cadence"]==60 for c in x["candidate_geometry"]]
        if not candidates:continue
        counts["candidate_cuts"]+=1;counts["candidates"]+=len(candidates)
        if cut>=t.start+timedelta(minutes=POLICY["opening_window_minutes"]):
            counts["outside_v1_window"]+=1;continue
        if not any("ifvg_first_strict_close" in c["comparators"] for c in candidates):
            counts["no_current_strict_close"]+=1;continue
        # The decision receives only the observer prefix and its prehistory.
        # Future suffix is consumed solely by the previously frozen bracket simulator.
        def simulate():
            return run(output=out,prefix_rows=o.rows,htf_history=history,
                bars=list(t.minute[(cut-t.prefix_start)//MIN:]),**terms)
        r=budget.step(cut,simulate);counts[r["status"]]+=1
        for c in r.get("eligibility",{}).get("results",[]):reasons.update(c["exclusions"])
        reviewed.append(dict(cut=cut.isoformat(),status=r["status"],result_sha256=digest(r)))
        if r["status"]=="offline_bracket_scenario":net.append(r["scenario"]["net_usd"])
    if len(o.rows)!=len(t.half):raise ValueError("Incomplete replay")
    return dict(day=t.day.isoformat(),session=t.session,status="complete",bars=len(o.rows),
        history_sha256=history["payload_sha256"],history_minutes=len(history["payload"]["minutes"]),
        counts=dict(counts),exclusions=dict(reasons),reviews=reviewed,
        simulated_positions=len(net),scenario_net_usd=round(sum(net),2),**FLAGS)

def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cov=COVERAGE.read_bytes();c=json.loads(cov)
    if sha256(cov).hexdigest()!=m["coverage_sha256"] or digest(m["rows"])!=m["manifest_sha256"]:
        raise ValueError("Archive manifest mismatch")
    datahash=sha256(DATA.read_bytes()).hexdigest()
    if datahash!=c["baseline_sha256"]:raise ValueError("Minute baseline identity mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    terms=dict(equity_usd="10000",risk_percent="0.5",commission_round_trip_usd="1.50",slippage_ticks_per_side=1)
    economics(**terms)
    budget=ResearchBudget("one_daily");rows=[]
    # Explicit exposed integration case, not a selected performance sample.
    for i,meta in sorted(enumerate(m["rows"]),key=lambda x:x[1]["start"]):
        if meta["day"]!="2026-09-16" or meta["session"]!="NY_AM":continue
        rows.append(replay_window(restore(private[i],meta),raw=raw,contract="MNQZ2026",
            budget=budget,days=5,terms=terms))
    if len(rows)!=1:raise ValueError("Expected exposed session")
    if sha256(DATA.read_bytes()).hexdigest()!=datahash:raise ValueError("Baseline changed")
    return dict(scope="exposed single-window integration only",budget_spec=BUDGET_SPEC,budget_spec_sha256=digest(BUDGET_SPEC),
        manifest_sha256=m["manifest_sha256"],baseline_sha256=datahash,economics=terms,budget_mode=budget.mode,
        windows=rows,full_day_coverage=False,untouched_holdout=False,contract_authenticated=False,
        receipt_clock_simulated=True,live_feed_connected=False,demo_connected=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps(r,indent=2))
