"""August M3 economic scenario bound to saved context; never an entry or fill."""
from datetime import datetime
from fractions import Fraction
from math import ceil
import json
from fede_2026_asia_pm_candidates import MIN
from fede_structure_liquidity_poi_tool import clock
from fede_2026_m3_destination_poi_review import inventory
from fede_m3_sequence419 import review,decode_request
from fede_2026_risk_position_review import money,count
from fede_day17_19_execution_review import ticks
from fede_local_journal_store import digest
from fede_2026_bound_context_review import digest as source_digest
from fede_2026_opportunity_ledger_review import ident
from fede_m2_economic418 import SOURCE,SOURCE_SHA

FIELDS={"known_at","evidence_ref","destination_id","trigger","entry_reference","take_profit",
        "stop_bar","stop_buffer_ticks","equity_usd","risk_percent","contracts",
        "entry_fee_per_contract","exit_fee_per_contract","entry_slippage_ticks","exit_slippage_ticks"}

def compare(request,sequence,plan):
    if request["instrument"]!="MNQ":raise ValueError("Only MNQ economic comparison supported")
    if not isinstance(plan,dict) or set(plan)!=FIELDS:raise ValueError("Exact M3 economic declaration required")
    q=decode_request(request["review"])
    if review(**q)!=sequence:raise ValueError("Sequence replay mismatch")
    if source_digest(json.loads(SOURCE.read_text(encoding="utf-8")))!=SOURCE_SHA:raise ValueError("Management source identity mismatch")
    cut=clock(q["cut"]);known=clock(datetime.fromisoformat(plan["known_at"]))
    if known!=cut:raise ValueError("Plan must share snapshot cutoff")
    ident(plan["evidence_ref"]);side=q["side"]
    if plan["destination_id"]!=sequence["destination"]["id"]:raise ValueError("Destination identity mismatch")
    trigger=sequence["trigger"]
    mode=plan["trigger"]
    if mode not in ("wick","close","context_only"):raise ValueError("Explicit comparator or context-only scenario required")
    if mode!="context_only" and (trigger is None or trigger[mode]!=cut.isoformat()):
        raise ValueError("Selected 30s comparator not observed at cutoff")
    _,zones=inventory(bars=q["bars"],decision=cut,direction=side)
    z=next(x for x in zones if x["id"]==plan["destination_id"])
    if {k:v for k,v in z.items() if k not in ("lower","upper")}!=sequence["destination"]:raise ValueError("Destination replay mismatch")
    lo,hi=ticks(z["lower"]),ticks(z["upper"])
    near,far=(lo,hi) if side==1 else (hi,lo)
    entry,target=ticks(plan["entry_reference"]),ticks(plan["take_profit"])
    if side*(near-entry)<=0 or side*(target-entry)<=0:raise ValueError("Destination and TP must be ahead of declared entry")
    relation=("before_near_edge" if side*(target-near)<0 else "near_edge" if target==near else
              "beyond_far_edge" if side*(target-far)>0 else "far_edge" if target==far else "inside_zone")
    formed=clock(datetime.fromisoformat(z["formed_at"]))
    target_reach=next(((clock(b["timestamp"])+MIN).isoformat() for b in q["bars"]
        if clock(b["timestamp"])>=formed and side*(ticks(b["high" if side==1 else "low"])-target)>=0),None)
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
    if mode=="context_only":blockers.append("context_only_no_trigger_binding")
    if total>budget:blockers.append("planned_quantity_exceeds_budget")
    if not z["unreached_ahead"]:blockers.append("destination_not_unreached_ahead")
    if target_reach: blockers.append("declared_tp_threshold_previously_reached")
    if relation=="beyond_far_edge":blockers.append("tp_beyond_selected_destination_review")
    be_offset=ceil(2*cost);be=entry+side*be_offset
    out=dict(format="fede_august_m3_economic/v1",sequence_sha256=sequence["review_sha256"],plan_sha256=digest(plan),
        source_management_sha256=SOURCE_SHA,known_at=known.isoformat(),evidence_ref=plan["evidence_ref"],trigger_comparator=mode,
        entry_ticks=entry,initial_stop_ticks=stop,stop_reference=dict(bar=anchor.isoformat(),extreme_ticks=extreme,buffer_ticks=buffer),
        destination=dict(id=z["id"],lower_ticks=lo,upper_ticks=hi,near_ticks=near,far_ticks=far,formed_at=z["formed_at"],
            unreached_ahead=z["unreached_ahead"],take_profit_ticks=target,tp_relation=relation,
            directional_offset_from_near_ticks=side*(target-near),first_tp_threshold_since_zone_formation=target_reach,
            source_tp_selected=None),
        risk=dict(budget_usd_exact=str(budget),per_contract_usd_exact=str(unit),total_usd_exact=str(total),
            contracts=n,maximum_whole_contracts=budget//unit,within_cap=total<=budget,
            gross_reward_risk_exact=str(Fraction(reward,dist)),net_reward_risk_exact=str((Fraction(reward,2)-cost)/unit)),
        break_even=dict(nominal_entry_ticks=entry,cost_neutral_comparator_ticks=be,offset_ticks=be_offset,
            intermediate_reference=None,automatic_amendment=False,source_exact_stop_price=None,amendment_authorized=False),
        blockers=list(dict.fromkeys(blockers)),comparison_ready=not blockers,
        source_stop_selector_certified=False,source_tp_rule_certified=False,source_be_rule_certified=False,
        equity_authenticated=False,provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,economic_sha256=digest(out))
