"""Exact October position accounting context, preserving the v1 management policy.

Stop references are arithmetic scenarios, not broker amendments or source rules.
"""
from pathlib import Path
from fractions import Fraction
from math import ceil
from fede_october_management411 import review as management, source as documentary, amount
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new
from fede_ifvg_version_scope import cues,window
from fede_2026_october_source_review409 import norm
from fede_2026_asia_pm_candidates import ROOT
PUBLIC=ROOT/"reports/fede_october_position_economics_section454_2026-12-12.json"
FLAGS=dict(execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
def source():
    r=documentary()
    p=ROOT/"reports/_source_caption_temp/section409/f95Gt3-iIvo.es-orig.vtt"
    s=norm(window(cues(p.read_bytes()),1070,1150))
    if not all(x in s for x in ("no se pone nunca","entrada siempre se va a ir promediando","minimo protegido")):
        raise ValueError("Management source anchor absent")
    return dict(video_id=r["video_id"],caption_sha256=r["caption_sha256"],
        spans=[[271,295],[301,325],[1045,1070],[1070,1150],[1240,1368]],
        averaging_and_protected_reference_described=True,automatic_be_during_averaging_rejected=True,
        exact_stop_selector=None,partial_schedule=None,reentry_after_flat=None,
        arithmetic_break_even_is_not_source_stop_rule=True,**FLAGS)
def project(q):
    r=management(q)
    side=q["side"];p=q["plan"];prior=amount(p["prior_daily_loss_usd"])
    cap=amount(p["trade_budget_usd"]);daily=amount(p["daily_budget_usd"])
    rows=[];initial=None
    for event,v in zip(q["events"],r["timeline"],strict=True):
        n=v["remaining"];net=Fraction(v["realized_net_usd_exact"])
        loss=Fraction(v["realized_loss_without_profit_credits_usd_exact"])
        signed_cost=Fraction(v["open_stop_cost_usd_exact"])
        exposure=Fraction(v["conservative_exposure_usd_exact"])
        if initial is None and event["kind"]=="entry":initial=exposure
        avg=None if not n else Fraction(v["weighted_entry_ticks_exact"])
        stop=v["stop_ticks"];residual=None;campaign=None;cost=None
        def threshold(offset):
            # Round in the favorable direction to the first whole tick.
            ref=side*ceil(side*avg+2*offset/n)
            return ref if ref>0 else None
        if n:
            cost=signed_cost-side*(avg-stop)*Fraction(n,2)
            if cost<0:raise ValueError("Inconsistent remaining cost")
            residual=threshold(cost)
            campaign=threshold(cost-net)
        hypothetical=net-signed_cost
        def projected(ref,include_realized):
            if ref is None:return None
            return str((net if include_realized else 0)+side*(ref-avg)*Fraction(n,2)-cost)
        rows.append(dict(event_id=v["event_id"],kind=v["kind"],remaining_contracts=n,
            weighted_entry_ticks_exact=None if avg is None else str(avg),reported_stop_ticks=stop,
            initial_exposure_usd_exact=None if initial is None else str(initial),
            residual_costs_including_modeled_exit_usd_exact=None if cost is None else str(cost),
            realized_net_usd_exact=str(net),realized_loss_without_profit_credit_usd_exact=str(loss),
            conservative_open_exposure_usd_exact=str(exposure-loss),
            conservative_total_exposure_usd_exact=str(exposure),
            signed_open_pnl_at_stop_usd_exact=str(-signed_cost),
            campaign_net_if_remaining_exited_at_modeled_stop_usd_exact=str(hypothetical),
            residual_cost_neutral_reference_ticks=residual,
            campaign_cost_neutral_reference_ticks=campaign,
            residual_net_at_rounded_reference_usd_exact=projected(residual,False),
            campaign_net_at_rounded_reference_usd_exact=projected(campaign,True),
            remaining_trade_budget_usd_exact=str(max(Fraction(0),cap-exposure)),
            remaining_daily_budget_usd_exact=str(max(Fraction(0),daily-prior-exposure)),
            within_trade_budget=v["within_trade_budget"],within_daily_budget=v["within_daily_budget"]))
    out=dict(format="fede_october_position_economics/v1",parent_review_sha256=r["review_sha256"],
        rows=rows,peak_conservative_exposure_usd_exact=r["peak_conservative_exposure_usd_exact"],
        historical_peak_within_trade_budget=r["within_trade_budget"],historical_peak_within_daily_budget=r["within_daily_budget"],
        accounting="FIFO, exact fractions, declared fees, modeled exit slippage; no profit credits in conservative exposure",
        cost_neutral_reference_is_not_stop_recommendation=True,market_feasibility_of_reference_not_evaluated=True,
        reentry_after_flat_unsupported=True,broker_records_authenticated=False,source_model_certified=False,**FLAGS)
    return dict(out,review_sha256=digest(out))
def fixture(side=1):
    def e(i,kind,**extra):
        t=f"2026-10-09T14:00:{i:02d}+00:00"
        return dict(id=str(i),kind=kind,at=t,known_at=t,evidence_ref="synthetic",**extra)
    px=lambda p: p if side==1 else 220-p
    return dict(instrument="MNQ",side=side,cut="2026-10-09T14:01:00+00:00",
        plan=dict(known_at="2026-10-09T14:00:00+00:00",evidence_ref="synthetic",initial_stop_ticks=px(90),
        trade_budget_usd=30,daily_budget_usd=50,prior_daily_loss_usd=20,exit_fee_per_contract_usd="1/2",slippage_ticks=1),
        events=[e(1,"entry",price_ticks=px(100),contracts=2,fee_usd=1,confirmation_id=None),
        e(2,"confirmation",basis="30s_ifvg",reference_id="synthetic gap"),
        e(3,"stop",stop_ticks=px(99),protected_reference="synthetic low",confirmation_id="2"),
        e(4,"entry",price_ticks=px(110),contracts=2,fee_usd=1,confirmation_id="2"),
        e(5,"exit",price_ticks=px(120),contracts=2,fee_usd=1),
        e(6,"exit",price_ticks=px(100),contracts=2,fee_usd=1)])
def build():
    return dict(section=454,source=source(),synthetic_long=project(fixture(1)),synthetic_short=project(fixture(-1)),
        source_example=False,no_new_backtest=True,source_model_certified=False,**FLAGS)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"))
    print("LONG",[(v["event_id"],v["conservative_total_exposure_usd_exact"],v["realized_net_usd_exact"],v["campaign_net_if_remaining_exited_at_modeled_stop_usd_exact"],v["residual_cost_neutral_reference_ticks"],v["campaign_cost_neutral_reference_ticks"]) for v in r["synthetic_long"]["rows"]],"SHA",digest(r),flush=True)
