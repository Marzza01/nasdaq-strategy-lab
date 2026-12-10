"""Observed geometry to bound manual-review diagnostics; never source assertions."""
from collections import Counter
from datetime import date, datetime, timedelta
import json
from fede_historical_context import PUBLIC as CONTEXT, PRIVATE as CACHE
from fede_historical_tapes import KIND, hashfile
from fede_2026_bound_context_review import digest, review, FLAGS
from fede_2026_opportunity_ledger_review import bounds, clock
from fede_2026_model_review_contract import SHARED, SPECIFIC
from fede_2026_asia_pm_candidates import ROOT

PUBLIC = ROOT / "reports/fede_historical_bound_review_section237_2026-12-10.json"
POLICIES = {"ifvg_first_wick", "ifvg_first_strict_close"}

def diagnose(packet, snapshot):
    i = packet["identity"]
    if set(i) != {"day","session","seconds","cut","gap_index","side"}:
        raise ValueError("Geometry identity shape")
    sec = i["seconds"]
    models = ["M1","M2"] if sec == 60 else ["M3"] if sec == 30 else None
    if type(sec) is not int or models is None or type(i["side"]) is not int or i["side"] not in (-1,1):
        raise ValueError("Geometry cadence or side")
    if packet["candidate_models"] != models or packet["unresolved_conditions"] != {m:list(SHARED+SPECIFIC[m]) for m in models}:
        raise ValueError("Geometry candidate scope")
    if (packet["source_model"] is not None or packet["source_opportunity"] is not None
        or packet["review_state"] != "abstain_or_review" or packet["execution_authorized"] is not False):
        raise ValueError("Geometry cannot supply source decisions")
    if digest(i) != packet["record_id"] or digest(snapshot) != packet["context_sha256"]:
        raise ValueError("Geometry digest mismatch")
    policies = packet["comparators"]
    if not policies or policies != sorted(set(policies)) or not set(policies) <= POLICIES:
        raise ValueError("Comparator scope")
    day = date.fromisoformat(i["day"]); cut = clock(datetime.fromisoformat(i["cut"]))
    start,end = bounds(day,i["session"])
    if cut.isoformat() != i["cut"] or not start <= cut < end or (cut-start)%timedelta(seconds=sec):
        raise ValueError("Geometry cutoff")
    n = (cut-start)//timedelta(seconds=sec)+120*60//sec-1
    if packet["context_key"] != f"{n}:{i['side']}" or type(i["gap_index"]) is not int or not 0<=i["gap_index"]<n:
        raise ValueError("Geometry reference")
    results = []
    for m in models:
        # Explicit diagnostic namespace, not an authenticated account/feed/opportunity.
        context = dict(account_scope="diagnostic_unknown_account", instrument="diagnostic_unverified_contract",
            feed_id="diagnostic_observed_research", day=day, session=i["session"], as_of=cut,
            model=m, opportunity_id="geometry_"+packet["record_id"]+"_"+m, trigger_seconds=sec)
        r = review(context=context,ledger_inputs=dict(day=day,session=i["session"],as_of=cut,events=[],coverage=[]))
        if (r["status"]!="abstain_or_review" or r["candidate_for_manual_review"] is not None
            or r["bound_opportunity"] is not None or r["contract_review"] is not None
            or any(r[k] is not False for k in FLAGS)
            or any(r["condition_evidence"].values()) or r["trigger_coverage_evidence"] is not None
            or r["budget_scope_evidence"] is not None):
            raise ValueError("Unexpected diagnostic promotion")
        results.append(dict(model=m,context_sha256=r["context_sha256"],blockers=r["blockers"]))
    return results

def build():
    parent = json.loads(CONTEXT.read_text(encoding="utf-8"))
    cache = json.loads(CACHE.read_text(encoding="utf-8"))
    if parent["kind"] != KIND or parent["source_assertions_added"] or parent["source_selected_opportunities"] or parent["execution_authorized"] or parent["untouched_holdout"]:
        raise ValueError("Parent scope")
    def index(rows):
        d={(r["day"],r["session"],r["seconds"]):r for r in rows}
        if len(d)!=len(rows) or len(d)!=172: raise ValueError("Window identities")
        return d
    px,cx=index(parent["rows"]),index(cache)
    if set(px)!=set(cx): raise ValueError("Window mismatch")
    seen=set(); bound=set(); totals=Counter(); blockers=Counter(); rows=[]
    for key,w in sorted(cx.items()):
        if digest(w["packets"])!=px[key]["packet_sha256"]:raise ValueError("Packet digest mismatch")
        batch=[];counts=Counter()
        for p in w["packets"]:
            i=p["identity"]
            if (i["day"],i["session"],i["seconds"])!=key or p["record_id"] in seen:raise ValueError("Packet identity")
            seen.add(p["record_id"])
            for r in diagnose(p,w["contexts"][p["context_key"]]):
                h=r["context_sha256"]
                if h in bound:raise ValueError("Duplicate bound context")
                bound.add(h);counts[r["model"]]+=1;blockers.update(r["blockers"])
                batch.append([p["record_id"],r])
        totals.update(counts)
        rows.append(dict(day=key[0],session=key[1],seconds=key[2],records=len(w["packets"]),model_review_counts=dict(counts),diagnostic_sha256=digest(batch)))
    if len(seen)!=6351 or len(bound)!=8421:raise ValueError("Cohort count")
    return dict(kind=KIND,parent_context_sha256=hashfile(CONTEXT),geometry_records=len(seen),bound_diagnostics=len(bound),
        model_review_counts=dict(totals),blocker_counts=dict(blockers),rows=rows,all_abstain=True,
        source_assertions_added=0,source_selected_opportunities=0,account_authenticated=False,untouched_holdout=False,
        execution_authorized=False,backtest_trades=0)

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
