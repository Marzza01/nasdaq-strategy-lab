"""Declared M2 economic comparison; no orders, fills or inferred source rules."""
from datetime import datetime
from fractions import Fraction
from math import ceil
import json
from fede_2026_asia_pm_candidates import ROOT,MIN
from fede_structure_liquidity_poi_tool import inventory,clock,compare_at
from fede_m2_sequence416 import review,decode_request
from fede_2026_risk_position_review import money,count
from fede_day17_19_execution_review import ticks
from fede_local_journal_store import digest
from fede_2026_bound_context_review import digest as source_digest
from fede_2026_opportunity_ledger_review import ident
SOURCE=ROOT/"reports/fede_m1_bracket_source_boundary_section404_2026-12-12.json"
SOURCE_SHA="bfc9092ccd07425bcbdfa5533847c2a1d5958cc0f596a3ae52b00581767a990f"
FIELDS={"known_at","evidence_ref","trigger","final_reference_id","intermediate_reference_id","target_offset_ticks",
        "entry_reference","stop_bar","stop_buffer_ticks","equity_usd","risk_percent","contracts",
        "entry_fee_per_contract","exit_fee_per_contract","entry_slippage_ticks","exit_slippage_ticks"}

def compare(request,sequence,plan):
    if request["instrument"]!="MNQ":raise ValueError("Only MNQ economic comparison supported")
    if not isinstance(plan,dict) or not FIELDS<=set(plan)<=FIELDS|{"liquidity_poi_selection"}:raise ValueError("Exact M2 economic declaration required")
    q=decode_request(request["review"])
    if review(**q)!=sequence:raise ValueError("Sequence replay mismatch")
    if source_digest(json.loads(SOURCE.read_text(encoding="utf-8")))!=SOURCE_SHA:raise ValueError("Management source identity mismatch")
    cut=clock(q["cut"]);known=clock(datetime.fromisoformat(plan["known_at"]))
    if known!=cut:raise ValueError("Plan must share decision cutoff")
    ident(plan["evidence_ref"]);side=q["side"]
    if plan["trigger"] not in ("wick","close") or sequence["chronology"][plan["trigger"]]!=cut.isoformat():
        raise ValueError("Selected comparison must be observed at decision cutoff")
    o=sequence["objectives"]
    if plan["final_reference_id"]!=o["final_reference_id"] or plan["intermediate_reference_id"]!=o["intermediate_reference_id"]:
        raise ValueError("Objective identity mismatch")
    inventory_output=inventory(bars=q["bars"],cut=cut,timeframes=(1,5),widths=(q["selection"]["pivot_width"],))
    inv=inventory_output["payload"]
    if inv["prefix_sha256"]!=sequence["prefix_sha256"]:raise ValueError("Prefix mismatch")
    levels={v["reference_id"]:v for v in inv["liquidity"]}
    final=ticks(levels[o["final_reference_id"]]["price"]);mid=ticks(levels[o["intermediate_reference_id"]]["price"])
    offset=plan["target_offset_ticks"]
    if type(offset) is not int:raise ValueError("Integer directional offset required")
    target=final+side*offset;entry=ticks(plan["entry_reference"])
    if not target>0 or not 0<side*(mid-entry)<side*(target-entry):raise ValueError("Invalid objective order")
    anchor=clock(datetime.fromisoformat(plan["stop_bar"]))
    rows=[b for b in q["bars"] if clock(b["timestamp"])==anchor]
    if len(rows)!=1 or anchor+MIN>cut:raise ValueError("Stop reference unavailable")
    extreme=ticks(rows[0]["low" if side==1 else "high"])
    buffer=count(plan["stop_buffer_ticks"],"stop buffer")
    stop=extreme-side*buffer;dist=side*(entry-stop)
    if stop<=0 or dist<=0:raise ValueError("Stop must be adverse")
    equity=money(plan["equity_usd"],"equity");pct=money(plan["risk_percent"],"risk percent")
    if equity<=0 or not Fraction(1,2)<=pct<=Fraction(7,10):raise ValueError("Positive equity and 0.5-0.7 percent required")
    n=count(plan["contracts"],"contracts",1)
    en=money(plan["entry_fee_per_contract"],"entry fee");ex=money(plan["exit_fee_per_contract"],"exit fee")
    ens=count(plan["entry_slippage_ticks"],"entry slippage");exs=count(plan["exit_slippage_ticks"],"exit slippage")
    cost=en+ex+Fraction(ens+exs,2);unit=Fraction(dist,2)+cost
    budget=equity*pct/100;total=n*unit;reward=side*(target-entry)
    blockers=list(sequence["manual_review"]["blockers"])+list(sequence["geometry_review"]["blockers"])
    if total>budget:blockers.append("planned_quantity_exceeds_budget")
    if o["final_first_reach"] or o["intermediate_first_reach"]:blockers.append("objective_already_reached")
    # Nominal cost-neutral stop relative to declared entry, with all declared costs.
    # No trigger or amendment inferred; costs may differ from actual fills.
    be_offset=ceil(2*cost);be=entry+side*be_offset
    out=dict(format="fede_august_m2_economic/v1",sequence_sha256=sequence["review_sha256"],plan_sha256=digest(plan),
      source_management_sha256=SOURCE_SHA,known_at=known.isoformat(),evidence_ref=plan["evidence_ref"],
      entry_ticks=entry,initial_stop_ticks=stop,stop_reference=dict(bar=anchor.isoformat(),extreme_ticks=extreme,buffer_ticks=buffer),
      objectives=dict(final_reference_id=o["final_reference_id"],final_reference_ticks=final,final_target_ticks=target,
         target_offset_ticks=offset,intermediate_reference_id=o["intermediate_reference_id"],intermediate_ticks=mid),
      risk=dict(budget_usd_exact=str(budget),per_contract_usd_exact=str(unit),total_usd_exact=str(total),
        contracts=n,maximum_whole_contracts=budget//unit,within_cap=total<=budget,
        gross_reward_risk_exact=str(Fraction(reward,dist)),net_reward_risk_exact=str((Fraction(reward,2)-cost)/unit)),
      break_even=dict(nominal_entry_ticks=entry,cost_neutral_comparator_ticks=be,offset_ticks=be_offset,
        intermediate_is_distinct=True,cost_neutral_before_intermediate=0<=side*(be-entry)<side*(mid-entry),
        source_scope="frequent contextual practice, not automatic",source_exact_stop_price=None,
        actual_intermediate_reach=None,amendment_authorized=False),
      blockers=list(dict.fromkeys(blockers)),comparison_ready=not blockers,
      source_stop_selector_certified=False,source_target_offset_certified=False,source_be_rule_certified=False,
      equity_authenticated=False,provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    if "liquidity_poi_selection" in plan:
        chosen=plan["liquidity_poi_selection"]
        if not isinstance(chosen,dict) or set(chosen)!={"liquidity_id","poi_id","selection_at","review_sha256","evidence_ref"}:
            raise ValueError("Exact liquidity/POI selection declaration required")
        if chosen["poi_id"]!=sequence["poi_reference_id"]:
            raise ValueError("Selected POI differs from M2 sequence")
        if not isinstance(chosen["selection_at"],str):
            raise ValueError("Explicit ISO liquidity/POI selection cutoff required")
        comparison=compare_at(output=inventory_output,bars=q["bars"],
            liquidity_id=chosen["liquidity_id"],poi_id=chosen["poi_id"],
            selection_at=datetime.fromisoformat(chosen["selection_at"]))
        if comparison["review_sha256"]!=chosen["review_sha256"]:
            raise ValueError("Liquidity/POI review binding mismatch")
        out["liquidity_poi_selection"]=dict(scope="m2_completed_prefix_only",
            evidence_ref=ident(chosen["evidence_ref"]),review=comparison,
            source_selection_confirmed=False,source_stop_or_target_rule_confirmed=False)
    return dict(out,economic_sha256=digest(out))
