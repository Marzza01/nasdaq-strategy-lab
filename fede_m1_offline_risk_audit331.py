"""Independent arithmetic and stop-path audit of section330 Asia decisions."""
from collections import Counter
from datetime import timedelta
from fractions import Fraction
from hashlib import sha256
import json
from fede_m1_offline_lookback_batch330 import PUBLIC as PRIOR,SPEC as PARENT
from fede_m1_offline_cohort import ROOT,MANIFEST,TAPES,COVERAGE,DATA,load,restore,Observer,ResearchBudget,history_for,ticks,MIN,FLAGS
from fede_m1_offline_bracket import run,V2_MODES
from fede_m1_opening_risk_audit import compact
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_offline_risk_section331_2026-12-11.json"
SPEC=dict(version="M1_RISK_AUDIT_331",parent_sha256=digest(PARENT),
    scope="all_Asia_PM_Oct14_decisions_both_lookbacks_all_modes",source_rule_confirmed=False)

def audit(r,bars,terms):
    """Independently recompute declared risk and first stop for this frozen stop-only case."""
    a=compact(r);p=r["plan"];side=p["side"];n=p["contracts"]
    fee=Fraction(terms["commission_round_trip_usd"]);slip=terms["slippage_ticks_per_side"]
    cap=Fraction(terms["equity_usd"])*Fraction(terms["risk_percent"])/100
    stop=p["stop_ticks"];target=p["target_ticks"];close=p["decision_close_ticks"]
    unit=Fraction(side*(close-stop)+2*slip,2)+fee
    if side not in (-1,1) or min(side*(close-stop),side*(target-close))<=0:
        raise ValueError("Invalid bracket")
    if (Fraction(p["budget_usd_exact"]),Fraction(p["planned_risk_per_contract_usd_exact"]),n)!=(cap,unit,cap//unit):
        raise ValueError("Independent risk mismatch")
    a.update(direction="long" if side==1 else "short",risk_cap_usd=float(cap),unit_risk_usd=float(unit),
        planned_risk_usd=float(n*unit),minimum_contract_budget_shortfall_usd=float(max(unit-cap,0)),
        structural_reward_risk_ratio=float(Fraction(side*(target-close),side*(close-stop))),
        arithmetic_exact=True)
    if r["status"]=="insufficient_risk_budget":
        if n!=0 or unit<=cap or "scenario" in r:raise ValueError("False zero-contract rejection")
        return dict(a,opening_path_not_needed=True)
    if r["status"]!="offline_bracket_scenario":raise ValueError("Unexpected risk-audit scenario")
    s=r["scenario"]
    if s["reason"] not in ("stop","stop_gap") or s["break_even_activated"] or s.get("partial_contracts_filled",0):
        raise ValueError("Expected original unmanaged stop path")
    entry=ticks(bars[0].open)+side*slip
    opening_risk=(Fraction(side*(entry-stop)+slip,2)+fee)*n
    if not 0<opening_risk<=cap or Fraction(r["opening_implied_risk_usd_exact"])!=opening_risk or entry!=ticks(s["entry_price"]):
        raise ValueError("Opening risk mismatch")
    if s["entry_bar_start"]!=bars[0].start.isoformat():raise ValueError("Opening time mismatch")
    prior_fav=prior_adv=0;hit=None
    mid=r.get("automatic_be_review",{})
    active_mid=mid.get("intermediate_ticks") if mid.get("status")=="enabled" else None
    for i,b in enumerate(bars):
        if b.start!=bars[0].start+i*MIN:raise ValueError("Noncontiguous audit path")
        op,hi,lo=(ticks(getattr(b,k)) for k in ("open","high","low"))
        adverse=lo if side==1 else hi;fav=hi if side==1 else lo
        if side*(op-stop)<=0:hit=(b,op,"stop_gap",False)
        elif side*(op-target)>=0:raise ValueError("Target gap preceded stop")
        elif side*(adverse-stop)<=0:hit=(b,stop,"stop",side*(fav-target)>=0)
        elif side*(fav-target)>=0:raise ValueError("Target preceded stop")
        if hit:break
        if active_mid is not None and side*(fav-active_mid)>=0:raise ValueError("Earlier BE activation omitted")
        prior_fav=max(prior_fav,side*(fav-entry));prior_adv=max(prior_adv,side*(entry-adverse))
    if hit is None:raise ValueError("Stop not observed")
    b,raw,reason,ambiguous=hit
    ex=raw-side*slip;gross=Fraction(side*(ex-entry)*n,2);net=gross-fee*n
    if (b.start.isoformat(),(b.start+MIN).isoformat(),reason,ambiguous,ex)!=(s["exit_bar_start"],s["exit_bar_end"],s["reason"],s["ambiguous_stop_target"],ticks(s["exit_price"])):
        raise ValueError("Stop path mismatch")
    if (gross,fee*n,net)!=(Fraction(str(s["gross_after_slippage_usd"])),Fraction(str(s["commission_round_trip_usd"])),Fraction(str(s["net_usd"]))):
        raise ValueError("Net arithmetic mismatch")
    return dict(a,opening_risk_usd=float(opening_risk),realized_loss_usd=float(-net),
        realized_loss_within_initial_cap=-net<=cap,minutes_to_exit_inclusive=i+1,
        prior_completed_bars_favorable_ticks=prior_fav,prior_completed_bars_adverse_ticks=prior_adv,
        exit_bar_target_also_touched=ambiguous,stop_path_verified=True,
        exit_bar_intrabar_order_known=False,actual_execution_verified=False)

def build():
    old=json.loads(PRIOR.read_text(encoding="utf-8"));m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if old["spec"]!=PARENT or old["spec_sha256"]!=digest(PARENT):raise ValueError("Prior spec mismatch")
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive integrity mismatch")
    if (old["manifest_sha256"],old["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Prior archive mismatch")
    raw=load(DATA);private=json.loads(TAPES.read_text(encoding="utf-8"))
    i,meta=next((i,r) for i,r in enumerate(m["rows"]) if (r["day"],r["session"])==("2026-10-14","ASIA_PM"))
    t=restore(private[i],meta);records=[];verified=0
    for days in (5,10):
        w=next(w for w in old["windows"][str(days)] if (w["day"],w["session"])==(meta["day"],meta["session"]))
        if w["status"]!="complete":raise ValueError("Prior incomplete window")
        o=Observer(day=t.day,session=t.session,feed_id="historical_archive_fixture",contract=PARENT["contract"],input_kind="offline_replay")
        h=history_for(o,raw,days)
        if h is None or h["payload_sha256"]!=w["history_sha256"]:raise ValueError("History mismatch")
        budgets={k:ResearchBudget(PARENT["budget_mode"]) for k in V2_MODES}
        expected={x["cut"]:x["results"] for x in w["review_hashes"]}
        seen=[];counts=Counter()
        for b,v in zip(t.half,t.volume_half,strict=True):
            cut=b.start+timedelta(seconds=30)
            out=o.ingest(dict(start=b.start,received_at=cut,feed_id=o.config["feed_id"],contract=PARENT["contract"],
                **{k+"_ticks":ticks(getattr(b,k)) for k in ("open","high","low","close")},volume=v))
            key=cut.isoformat()
            if key not in expected:continue
            path=list(t.minute[(cut-t.prefix_start)//MIN:]);results={}
            for mode in V2_MODES:
                def simulate():
                    return run(output=out,prefix_rows=o.rows,htf_history=h,bars=path,
                        management=mode,policy_version="v2",**PARENT["economics"])
                r=budgets[mode].step(cut,simulate)
                if digest(r)!=expected[key][mode]:raise ValueError("Original decision hash mismatch")
                verified+=1;results[mode]=r
            if len({r["status"] for r in results.values()})!=1:raise ValueError("Mode status mismatch")
            status=results["fixed"]["status"];counts[status]+=1;seen.append(key)
            if status in ("insufficient_risk_budget","offline_bracket_scenario"):
                if any(r["plan"]!=results["fixed"]["plan"] for r in results.values()):raise ValueError("Plan differs by mode")
                records.append(dict(lookback_days=days,cut=key,status=status,
                    modes={k:audit(v,path,PARENT["economics"]) for k,v in results.items()}))
            if len(seen)==len(expected):break
        if seen!=list(expected) or dict(counts)!=w["counts"]["fixed"]:raise ValueError("Decision coverage mismatch")
        print("VERIFIED",days,len(seen),dict(counts),flush=True)
    if len(records)!=4 or verified!=36:raise ValueError("Unexpected frozen audit coverage")
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    return dict(spec=SPEC,spec_sha256=digest(SPEC),prior_report_sha256=digest(old),baseline_sha256=baseline,
        all_original_result_hashes_match=True,verified_mode_results=verified,distinct_audited_risk_cuts=2,
        records=records,policy_changed=False,independent_evaluation=False,contract_authenticated=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SPEC",r["spec_sha256"],flush=True)
    for x in r["records"]:print("AUDIT",x["lookback_days"],x["cut"],json.dumps(x["modes"]["fixed"]),flush=True)
    for x in r["records"]:
        print("MANAGEMENT",x["lookback_days"],x["cut"],{k:{f:v.get(f) for f in ("automatic_be_status","partial_status","break_even_activated","partial_contracts_filled")} for k,v in x["modes"].items()},flush=True)
