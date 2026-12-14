"""August cross-model session review of saved, replayed dossiers.
Logical read-only operation; existing stores retain their verification protocols.
"""
from datetime import date,datetime
from pathlib import Path
from contextlib import ExitStack
import argparse
from fede_2026_session_budget_review import review_budget
from fede_2026_opportunity_ledger_review import clock,bounds
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
from fede_m1_review_workflow import open_pair,read_packet
from fede_m2_dossier417 import M2Store
from fede_m3_dossier420 import M3Store
from fede_october_dossier413 import read_json

MODELS=("M1","M2","M3")
FLAGS=("execution_authorized","trade_signal","backtest_trade","live_order")
def find(rows,h):
    matches=[r for r in rows if r["row_hash"]==h]
    if len(matches)!=1:raise ValueError("Unknown or ambiguous dossier hash")
    return matches[0]
def safe(r):
    if any(r.get(k) is not False for k in FLAGS):raise ValueError("Unexpected authorization")

def selected_poi_projection(model,result):
    """Expose only replayed, explicitly bound selections; absence is not no-entry."""
    if model=="M1":
        objective=result["sections"]["objective_risk"]
        declaration=None if objective is None else objective["objective_declaration"]
        bound=None if declaration is None else declaration.get("liquidity_poi_selection")
        if bound is None:return {}
        parent=objective["objective_declaration_sha256"]
        r=bound["review"]
        status="declared_pair"
    else:
        economic=result.get("economic")
        if economic is None:return {}
        key="poi_role_selection" if model=="M3" else "liquidity_poi_selection"
        bound=economic.get(key)
        if bound is None:return {}
        parent=economic["economic_sha256"]
        r=bound if model=="M3" else bound["review"]
        status="declared_roles" if model=="M3" else "declared_pair"
    if r["review_sha256"]!=digest({k:v for k,v in r.items() if k!="review_sha256"}):
        raise ValueError("POI review digest mismatch")
    if r["execution_authorized"] is not False or bound["source_selection_confirmed"] is not False:
        raise ValueError("Unexpected POI authorization")
    return {"poi_selection":dict(status=status,scope=bound["scope"],parent_declaration_sha256=parent,
        review_sha256=r["review_sha256"],review=r,source_selection_confirmed=False,
        declared_selection_clock_authenticated=False,execution_authorized=False)}


def collect(model,store,h,cut,*,verified_rows=None):
    rows=store.history() if verified_rows is None else verified_rows;r=find(rows,h)
    if model=="M1":
        if r["kind"]!="integrated_review":raise ValueError("M1 integrated review required")
        raw=r["input"];result=r["result"];safe(result)
        identity=result["identity"]
        related=[x for x in rows if x.get("kind")=="integrated_review" and all(x["input"].get(k)==raw[k] for k in ("observer_seq","observer_row_hash","record_id"))]
        if related[-1]["row_hash"]!=h:raise ValueError("Superseded M1 review")
        if clock(datetime.fromisoformat(identity["cut"]))!=cut:raise ValueError("Dossier cutoff mismatch")
        a=result["sections"]["abstention"];core=result["sections"]["core"]
        manual=list(a["observer_blockers"])+list(a["reported_review_blockers"])
        geometry=list(a["geometry_diagnostics"])+list(a["missing_declarations"])
        economics=a["declared_economics"]
        eb=[] if economics is not None else ["economic_declaration_missing"]
        if economics is not None and not economics["positive_net_reward"]:eb.append("nonpositive_net_reward")
        # M1 bound context carries its own account/session ledger, not a generic opportunity state.
        from fede_m1_evidence_store import restore
        ctx=restore(raw).get("context_packet")
        declared_budget=None if ctx is None else review_budget(**ctx["ledger_inputs"])
        return dict(model=model,row_hash=h,review_sha256=result["review_sha256"],cut=identity["cut"],
            conditions=result["source_conditions"],manual_blockers=manual,geometry_blockers=geometry,economic_blockers=eb,
            economic_present=economics is not None,declared_budget=declared_budget,opportunity_states=None,
            opportunity_id=identity["record_id"],trade_taken=None,day_suitable=None,
            instrument=None if ctx is None else ctx["context"]["instrument"],feed_id=None if ctx is None else ctx["context"]["feed_id"],
            source_certified=False,retrospective_snapshot=True,**selected_poi_projection(model,result))
    if model not in ("M2","M3"):raise ValueError("Unsupported model")
    if [x for x in rows if x["dossier_id"]==r["dossier_id"]][-1]["row_hash"]!=h:raise ValueError("Superseded dossier revision")
    result=r["result"];seq=result["sequence"];safe(seq)
    if clock(datetime.fromisoformat(seq["cut"]))!=cut:raise ValueError("Dossier cutoff mismatch")
    e=result.get("economic");g=seq["manual_review"];safe(g)
    if e is not None:safe(e)
    eb=["economic_declaration_missing"] if e is None else list(e["blockers"])
    ctx=r["request"]["review"]["context"]
    def value(k):return None if ctx[k] is None else ctx[k]["value"]
    return dict(model=model,row_hash=h,review_sha256=seq["review_sha256"],cut=seq["cut"],
        conditions=g["condition_states"][model],manual_blockers=list(g["blockers"]),
        geometry_blockers=list(seq["geometry_review"]["blockers"]),economic_blockers=eb,
        economic_present=e is not None,declared_budget=None,opportunity_states=g["opportunities"],
        opportunity_id=r["dossier_id"],trade_taken=value("trade_taken"),day_suitable=value("day_suitable"),
        instrument=result["instrument"],feed_id=result["feed_id"],source_certified=False,retrospective_snapshot=True,
        **selected_poi_projection(model,result))

def review(*,ledger_inputs,stores,selection,verified_rows=None):
    if set(selection)!=set(MODELS) or set(stores)!=set(MODELS):raise ValueError("Explicit three model slots required")
    cut=clock(ledger_inputs["as_of"]);budget=review_budget(**ledger_inputs);safe(budget)
    states=budget["ledger"]["model_states"]
    blockers=list(budget["blockers"]);cases={};prefixes={}
    multi=sum(h is not None for h in selection.values())>1
    for m in MODELS:
        h=selection[m]
        if h is None:
            cases[m]=None
            if states[m]=="available":blockers.append(m+":available_without_dossier")
            continue
        if stores[m] is None:raise ValueError("Selected review requires its store")
        rows=stores[m].history() if verified_rows is None else verified_rows[m]
        c=collect(m,stores[m],h,cut,verified_rows=rows);cases[m]=c
        if multi:
            from fede_august_session_market_consistency import extract
            prefixes[m]=extract(m,stores[m],find(rows,h))
        if c["opportunity_states"] is not None and c["opportunity_states"]!=states:
            blockers.append(m+":opportunity_declarations_conflict_with_session")
        if c["declared_budget"] is not None and c["declared_budget"]!=budget:
            blockers.append(m+":bound_budget_conflicts_with_session")
        if states[m]=="available":
            active_ids=[oid for oid,state in budget["ledger"]["opportunity_states_by_model"][m] if state=="available"]
            if active_ids!=[c["opportunity_id"]]:blockers.append(m+":dossier_opportunity_identity_mismatch")
            if m!="M1":
                if c["trade_taken"] is not budget["session_trade_taken"]:blockers.append(m+":session_trade_declaration_conflict")
                if c["day_suitable"] is not budget["ledger"]["day_conditions_good"]:blockers.append(m+":day_suitability_declaration_conflict")
            for k in ("manual_blockers","geometry_blockers","economic_blockers"):
                blockers.extend(m+":"+k+":"+v for v in c[k])
            if any(v!="confirmed" for v in c["conditions"].values()):blockers.append(m+":conditions_not_all_confirmed")
    identities={(c["instrument"],c["feed_id"]) for c in cases.values() if c is not None}
    if any(i is None or f is None for i,f in identities):blockers.append("dossier_market_identity_unresolved")
    if len(identities)>1:blockers.append("dossier_market_identity_conflict")
    market={}
    if multi:
        from fede_august_session_market_consistency import reconcile
        consistency=reconcile(cases,prefixes)
        blockers.extend(consistency["blockers"])
        market["market_consistency"]=consistency
    active=[m for m in MODELS if states[m]=="available"]
    # No automatic choice, and no inferred absence of an earlier setup.
    if len(active)!=1:blockers.append("single_available_model_not_established")
    if len(active)==1 and any(states[m]!="no_entry" for m in MODELS[:MODELS.index(active[0])]):
        blockers.append("prior_opportunity_not_resolved_as_no_entry")
    out=dict(format="fede_august_session_review/v1",cut=cut.isoformat(),ny_civil_date=budget["ledger"]["ny_civil_date"],
        session=budget["ledger"]["session"],budget_review=budget,cases=cases,available_models=active,
        blockers=list(dict.fromkeys(blockers)),comparison_ready=not blockers,
        selected_model=None,source_model_certified=False,account_authenticated=False,provider_authenticated=False,
        independent_store_snapshots=True,atomic_cross_store_snapshot=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False,**market)
    return dict(out,review_sha256=digest(out))

def decode_ledger(q):
    from copy import deepcopy
    q=deepcopy(q);q["day"]=date.fromisoformat(q["day"]);q["as_of"]=datetime.fromisoformat(q["as_of"])
    for item in [*q["events"],*q["coverage"],*q.get("execution_reports",[]),q.get("day_suitability"),q.get("budget_plan"),q.get("prior_execution_coverage")]:
        if item is not None:
            for k in ("event_at","known_at","start","end"):
                if k in item:item[k]=datetime.fromisoformat(item[k])
    return q

def run_request(q,*,base_dir=None,include_precedence=False,include_complete=False):
    # CLI retains original cwd resolution; UI resolves relative paths beside manifest.
    def local(v):
        if not isinstance(v,str) or not v.strip():raise ValueError("Explicit local file path required")
        p=Path(v)
        return p if base_dir is None or p.is_absolute() else Path(base_dir)/p
    expected={"ledger","dossiers"}
    optional={"position_lifecycle","scenario_adjudications"}
    if not expected.issubset(set(q)) or set(q)-expected-optional or set(q["dossiers"])!=set(MODELS):
        raise ValueError("Exact session request required")
    if set(q)&optional and not include_complete:
        raise ValueError("Complete-review inputs require complete review export")
    with ExitStack() as stack:
        stores={};selected={}
        for m,s in q["dossiers"].items():
            if s is None:stores[m]=None;selected[m]=None;continue
            if m=="M1":
                if set(s)!={"observer","evidence","config","row_hash"}:raise ValueError("Exact M1 pair required")
                stores[m]=stack.enter_context(open_pair(local(s["observer"]),local(s["evidence"]),read_packet(local(s["config"]))))
            else:
                if set(s)!={"database","row_hash"}:raise ValueError("Exact dossier reference required")
                stores[m]=stack.enter_context((M2Store if m=="M2" else M3Store)(local(s["database"])))
            selected[m]=s["row_hash"]
        inputs=decode_ledger(q["ledger"])
        if include_complete:
            if include_precedence:raise ValueError("Complete review already includes precedence")
            rows={m:stores[m].history() for m in MODELS if stores[m] is not None}
            r=review(ledger_inputs=inputs,stores=stores,selection=selected,verified_rows=rows)
            from fede_august_session_complete516 import (
                project,decode_position_lifecycle,decode_scenario_adjudications)
            position_lifecycle=None if "position_lifecycle" not in q else decode_position_lifecycle(q["position_lifecycle"])
            scenario_adjudications=None if "scenario_adjudications" not in q else decode_scenario_adjudications(q["scenario_adjudications"])
            r=project(r,inputs,stores,selected,rows,position_lifecycle=position_lifecycle,
                scenario_adjudications=scenario_adjudications)
            # Recheck each selected dossier against a newly verified history.
            # This catches a changed selection, not all possible cross-store races.
            cut=clock(inputs["as_of"])
            for m,h in selected.items():
                if h is None:continue
                c=collect(m,stores[m],h,cut)
                if c!=r["session_review"]["cases"][m]:raise ValueError("Session changed during complete review")
        else:
            r=review(ledger_inputs=inputs,stores=stores,selection=selected)
    # Normalize tuple/list representations to the exported JSON contract.
    from fede_local_journal_ui import strict_json
    if include_precedence:
        from fede_august_precedence_clocks470 import project
        p=project(**decode_ledger(q["ledger"]))
        if p["current_budget_sha256"]!=digest(r["budget_review"]):raise ValueError("Budget identity mismatch")
        out=dict(format="fede_august_session_review_with_precedence/v1",session_review=r,precedence=p,selected_model=None,source_model_certified=False,**dict.fromkeys(FLAGS,False))
        r=dict(out,review_sha256=digest(out))
    return strict_json(canonical(r))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--request",required=True);p.add_argument("--output",required=True);p.add_argument("--complete",action="store_true");a=p.parse_args()
    r=run_request(read_json(a.request),include_complete=a.complete)
    write_new(a.output,canonical(r).encode("utf-8"));print(r["review_sha256"])
if __name__=="__main__":main()
