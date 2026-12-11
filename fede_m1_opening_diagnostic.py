"""Frozen V1/V2 selection diagnostics only; no execution or future-path input."""
from collections import Counter,defaultdict
from datetime import date,timedelta
from hashlib import sha256
import json
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,history_for,ticks,FLAGS,calendar
from fede_m1_offline_policy import _evaluate as v1,POLICY_SHA256 as V1
from fede_m1_offline_policy_v2 import _evaluate as v2,POLICY_SHA256 as V2
from fede_2026_model_review_contract import observer_m1_review
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_opening_diagnostic_section320_2026-12-11.json"
SPEC=dict(version="M1_OPENING_DIAGNOSTIC_V1",policies=[V1,V2],
    selection="next_four_complete_paired_calendar_eligible_dates_after_2026-09-17",
    contract="MNQZ2026",nominal_prior_weekdays=5,opening_minutes=30,
    candidate_scope="current_strict_close_only",future_path_access=False,untouched_holdout=False)

def select(rows):
    grouped=defaultdict(list)
    for i,r in enumerate(rows):
        if r["day"]>"2026-09-17":grouped[r["day"]].append((i,r))
    out=[]
    for d,items in sorted(grouped.items()):
        if len(items)!=2 or {r["session"] for _,r in items}!={"NY_AM","ASIA_PM"}:continue
        if not all(calendar(date.fromisoformat(d),r["session"],SPEC["contract"])["calendar_permits_observation"] for _,r in items):continue
        out.extend(sorted(items,key=lambda x:x[1]["start"]))
        if len(out)==8:break
    if len(out)!=8:raise ValueError("Insufficient fixed paired dates")
    return out

def pair_failures(p):
    q=p["triggers"]["first_strict_close"]
    if q["weak_bar_order"]:return []
    out=[]
    if not q["poi_formed_by_trigger_bar_start"]:out.append("poi_not_formed_by_trigger_start")
    if not q["poi_not_invalidated_through_trigger"]:out.append("poi_not_alive_at_trigger")
    if not p["valid_at_contact"]:out.append("poi_invalid_at_contact")
    if p["penetration_vs_contact"]=="after":out.append("contact_precedes_penetration")
    if p["first_departure_bar"] is None:out.append("departure_unobserved")
    for k in ("penetration","contact","departure"):
        if q[k+"_vs_trigger"]=="after":out.append(k+"_after_trigger")
    if not out:out.append("other_weak_order_failure")
    return out

def sequence(row):
    ctx=row.get("expanded_opening_context")
    if ctx is None:return dict(category="missing_expanded_context",pair_count=0,weak_pairs=0,pair_failures={})
    refs=[r for r in ctx["opening_liquidity"]["references"] if r["penetration_phase"]=="at_or_after_open"]
    zones=[z for z in ctx["opening_poi"]["zones"] if z["opening_contact_bar"] is not None]
    pairs=ctx["opening_sequence"]["pairs"]
    if len(pairs)!=len(refs)*len(zones):raise ValueError("Opening Cartesian pair mismatch")
    weak=sum(p["triggers"]["first_strict_close"]["weak_bar_order"] for p in pairs)
    if weak:category="weak_sequence_present"
    elif not refs and not zones:category="no_opening_penetration_or_poi_contact"
    elif not refs:category="no_opening_penetration"
    elif not zones:category="no_opening_poi_contact"
    else:category="pairs_present_none_weak"
    return dict(category=category,opening_penetrations=len(refs),contacted_pois=len(zones),
        pair_count=len(pairs),weak_pairs=weak,pair_failures=dict(Counter(x for p in pairs for x in pair_failures(p))))

def replay(t,raw):
    o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=SPEC["contract"],input_kind="offline_replay")
    if (o.prefix_start,o.start,o.end)!=(t.prefix_start,t.start,t.end):raise ValueError("Tape clock mismatch")
    h=history_for(o,raw,SPEC["nominal_prior_weekdays"])
    if h is None:return dict(day=t.day.isoformat(),session=t.session,status="missing_history",**FLAGS)
    counts=Counter();cats=Counter();pairs=Counter();exclusions={"v1":Counter(),"v2":Counter()};records=[]
    for b,v in zip(t.half,t.volume_half,strict=True):
        cut=b.start+timedelta(seconds=30)
        out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=SPEC["contract"],
            **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
        cs=[c for x in out["payload"]["observations"] if x["cadence"]==60 for c in x["candidate_geometry"]]
        if not cs:continue
        counts["all_candidate_cuts"]+=1;counts["all_candidates"]+=len(cs)
        if cut>=t.start+timedelta(minutes=SPEC["opening_minutes"]):continue
        strict={c["record_id"] for c in cs if "ifvg_first_strict_close" in c["comparators"]}
        if not strict:continue
        counts["strict_cuts"]+=1
        rows=observer_m1_review(out,prefix_rows=o.rows,htf_history=h)
        if {r["record_id"] for r in rows}!={c["record_id"] for c in cs}:raise ValueError("Review identity mismatch")
        selected={"v1":0,"v2":0}
        for r in rows:
            if r["record_id"] not in strict:continue
            if any(v!="unresolved" for v in r["source_conditions"].values()):raise ValueError("Source promotion")
            d=sequence(r);cats[d["category"]]+=1;pairs.update(d["pair_failures"])
            counts["strict_candidates"]+=1
            results={"v1":v1(r),"v2":v2(r)}
            for name,x in results.items():
                if any(x[k] for k in ("trade_signal","execution_authorized","backtest_trade")):raise ValueError("Unexpected authorization")
                exclusions[name].update(x["exclusions"])
                selected[name]+=int(x["scenario_eligible"])
                counts[name+"_eligible_candidates"]+=int(x["scenario_eligible"])
            records.append(dict(cut=cut.isoformat(),record_id=r["record_id"],diagnostic=d,
                results={k:dict(eligible=v["scenario_eligible"],exclusions=v["exclusions"],sha256=digest(v)) for k,v in results.items()}))
        for name,n in selected.items():counts[name+"_eligible_cuts"]+=int(n>0)
    if len(o.rows)!=420:raise ValueError("Incomplete replay")
    return dict(day=t.day.isoformat(),session=t.session,status="complete",bars=len(o.rows),
        history_sha256=h["payload_sha256"],counts=dict(counts),sequence_categories=dict(cats),
        overlapping_pair_failures=dict(pairs),policy_exclusions={k:dict(v) for k,v in exclusions.items()},records=records,**FLAGS)

def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();c=json.loads(cov)
    baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=c["baseline_sha256"]:
        raise ValueError("Input identity mismatch")
    chosen=select(m["rows"]);print("FROZEN "+str([(r["day"],r["session"]) for _,r in chosen]),flush=True)
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"));rows=[]
    for i,meta in chosen:
        r=replay(restore(private[i],meta),raw);rows.append(r)
        print("WINDOW "+r["day"]+" "+r["session"]+" "+r["status"]+" "+str(r.get("counts")),flush=True)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Baseline changed")
    def totals(key):
        c=Counter()
        for r in rows:c.update(r.get(key,{}))
        return dict(c)
    return dict(spec=SPEC,spec_sha256=digest(SPEC),manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,
        selected_windows=len(chosen),complete_windows=sum(r["status"]=="complete" for r in rows),windows=rows,
        totals=totals("counts"),sequence_categories=totals("sequence_categories"),overlapping_pair_failures=totals("overlapping_pair_failures"),
        source_contract_authenticated=False,independent_evaluation=False,receipt_clock_simulated=True,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("spec_sha256","complete_windows","totals","sequence_categories","overlapping_pair_failures")},indent=2),flush=True)
