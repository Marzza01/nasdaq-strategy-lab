"""Fail-closed source-fidelity gate for Fede, Fabio and the mixed research model."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports/strategy_fidelity_gate_2026-12-01.json"
def build_gate(fede:dict, fabio:dict, intake:dict, alignment:dict|None=None, profile_framing:dict|None=None, regime_context:dict|None=None)->dict:
    if not all(isinstance(x,dict) for x in (fede,fabio,intake)):
        raise TypeError("input reports must be dictionaries")
    ready=int(fede.get("ready_specs",0)); scenarios=int(fede.get("scenarios_executed",0))
    dates=int(len(intake.get("valid_filename_dates",[])))
    files=fabio.get("results",[])
    alignment=alignment or {}
    profile_framing=profile_framing or {}
    framing_context=profile_framing.get("next_session_context",{})
    framing_composite=framing_context.get("composite_profile") or {}
    framing_sessions=int(profile_framing.get("observed_sessions",0))
    regime_context=regime_context or {}
    regime_comparison=regime_context.get("comparison",{})
    regime_metrics=regime_comparison.get("metrics",{})
    def ratio_summary(name):
        detail=regime_metrics.get(name,{}).get("later_over_earlier",{})
        return {"ratio":detail.get("median_ratio_later_over_earlier"),
                "bootstrap_ci95":detail.get("bootstrap_ci95")}
    alignment_summary={str(x.get("timeframe_minutes")):{
        "three_way_aligned_bars":int(x.get("three_way_alignment",0)),
        "value_candle_conflict_bars":int(x.get("value_candle_conflicts",0)),
        "complete_bars":int(x.get("complete_bars",0))
    } for x in alignment.get("summaries",[])}
    has_1m=any(r.get("tf")==1 and r.get("symbol")=="NQZ6" for r in files)
    has_5m=any(r.get("tf")==5 and r.get("symbol")=="NQZ6" for r in files)
    return {
      "live_authorized":False,"historical_pnl_authorized":False,"real_money_disabled":True,
      "as_of":"2026-12-01",
      "fede":{"status":"blocked_no_adjudicated_source_faithful_specs" if ready==0 or scenarios==0 else "requires_independent_review",
        "ready_execution_specs":ready,"historical_scenarios_executed":scenarios,
        "candidate_rows":int(fede.get("input_rows",0)),"strategy_fully_validated":False,
        "day28_single_fvg_path_gate_implemented":True,
        "manual_liquidity_target_and_visual_clarity_required":True,
        "blockers":["Manual source-linked adjudication remains empty",
          "Daily Bias/POI/sweep and visual IFVG path must be confirmed per case",
          "Model 3 remains manual-review-only until its mechanics are resolved"]},
      "fabio":{"status":"blocked_one_session_and_missing_source_components","tick_sessions":dates,
        "one_minute_candle_profiles_available":has_1m,"five_minute_candle_profiles_available":has_5m,
        "implemented_observables":["executed bid/ask delta","CVD","VWAP","OHLC from executed prints","price-level footprint","per-candle buy/sell delta peaks","developing profile","tape activity per second"],
        "proxies_not_equivalent_to_original":["absorption from effort/result","big trades from largest print","68% value-area target with unverified expansion/tie-break algorithm"],
        "missing_source_components":["NASDAQ Effort proprietary model","IVB rule extraction and implementation",
          "multi-session tick history and exact source-specific profile merge/interpretation rules","MBO identity/queue evidence","multi-year dated NQ order-flow history",
          "exact range-box configuration and discretionary trailing logic"],
        "models":{
          "intraday_drift":{"eligible_for_pnl_backtest":False,"reason":"requires source confirmations, multi-year NQ order flow and non-mechanical management rules"},
          "aggressive_scalping":{"eligible_for_pnl_backtest":False,"reason":"one-day sample and exact entry/stop/realignment rules not fully specified"},
          "balance_mean_reversion":{"eligible_for_pnl_backtest":False,"reason":"balance-wall selection and exact risk/exit rules require primary lesson review"},
          "profile_framing_ivb":{"eligible_for_pnl_backtest":False,"reason":"IVB not extracted; one tick day cannot validate weekly/daily regime"}},
        "one_day_alignment_descriptors_not_trades":alignment_summary,
        "profile_framing":{
          "measurement_module_available":bool(profile_framing),
          "observed_profile_sessions":framing_sessions,
          "multi_session_migration_available":framing_sessions>=2,
          "composite_sessions_in_next_context":int(framing_composite.get("session_count",0)),
          "context_status":framing_context.get("status","not_run"),
          "value_area_target_fraction":0.68 if profile_framing else None,
          "automated_bias":False,"trade_signal_generated":False,"pnl_generated":False},
        "market_regime_context":{
          "available":bool(regime_context),
          "status":regime_context.get("status","not_run"),
          "sample_sessions":int(regime_context.get("sessions",0)),
          "session_scope":regime_context.get("session_scope","not_run"),
          "full_session_coverage":bool(regime_context.get("full_session_coverage",False)),
          "range_pct_later_over_earlier":ratio_summary("range_pct_of_open"),
          "realized_volatility_pct_later_over_earlier":ratio_summary("realized_volatility_pct"),
          "directional_efficiency_later_over_earlier":ratio_summary("directional_efficiency"),
          "not_used_as_strategy_filter":bool(regime_context.get("not_used_as_strategy_filter",regime_context.get("no_strategy_filter_applied",False))),
          "no_strategy_signals_generated":bool(regime_context.get("no_strategy_signals_generated",regime_context.get("no_trade_signals_generated",False))),
          "no_pnl_generated":bool(regime_context.get("no_pnl_generated",regime_comparison.get("no_pnl_generated",False)))},
        "es_role":"comparative data only; not pooled into Fabio strategy validation"},
      "mixed":{"status":"blocked_until_individual_models_validated","eligible_for_pnl_backtest":False,
        "reason":"combining incomplete models would hide attribution and fidelity errors"},
      "fede_pnl_backtest_eligible":False,"fabio_pnl_backtest_eligible":False,
      "mixed_pnl_backtest_eligible":False}
def main():
    fede=json.loads((ROOT/"reports/fede_fidelity_replay_2026-11-30.json").read_text(encoding="utf-8"))
    fabio=json.loads((ROOT/"reports/fabio_executed_footprint_2026-11-30.json").read_text(encoding="utf-8"))
    intake=json.loads((ROOT/"reports/fabio_multiday_intake_2026-11-29.json").read_text(encoding="utf-8"))
    alignment=json.loads((ROOT/"reports/fabio_candle_profile_alignment_2026-12-01.json").read_text(encoding="utf-8"))
    profile_framing=json.loads((ROOT/"reports/fabio_profile_framing_2026-12-01.json").read_text(encoding="utf-8"))
    regime_context=json.loads((ROOT/"reports/fabio_regime_context_132_2026-12-01.json").read_text(encoding="utf-8"))
    result=build_gate(fede,fabio,intake,alignment,profile_framing,regime_context)
    REPORT.parent.mkdir(parents=True,exist_ok=True)
    REPORT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()

