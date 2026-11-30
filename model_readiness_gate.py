"""Fail-closed readiness gate for the B-2026 MNQ research models."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
INPUTS = {
    "cross_model": REPORTS / "cross_model_portfolio_audit_2026-11-29.json",
    "hybrid": REPORTS / "hybrid_c_stability_audit.json",
    "fabio": REPORTS / "fabio_multiday_intake_2026-11-29.json",
    "fede_replay": REPORTS / "fede_b2026_scenario_replay_423.json",
    "fede_boundary": REPORTS / "fede_b2026_priority_entry_boundary_audit_2026-11-29.json",
}
OUTPUT_JSON = REPORTS / "model_readiness_gate_2026-11-30.json"
OUTPUT_MD = ROOT / "MODEL_READINESS_GATE_2026-11-30.md"


def _need(obj: dict[str, Any], key: str, label: str) -> Any:
    if key not in obj:
        raise ValueError(f"missing required field {label}.{key}")
    return obj[key]


def _finite(value: Any, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label} must be numeric")
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be numeric") from exc
    if not (-float("inf") < result < float("inf")):
        raise ValueError(f"{label} must be finite")
    return result


def _hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_readiness_report(
    cross_model: dict[str, Any],
    hybrid: dict[str, Any],
    fabio: dict[str, Any],
    fede_replay: dict[str, Any],
    fede_boundary: dict[str, Any],
    *,
    additional_cost_per_trade_usd: float = 1.0,
    minimum_trade_count: int = 100,
    minimum_positive_months: int = 4,
    source_hashes: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Summarize frozen reports; no signal generation, tuning or promotion."""
    cost = _finite(additional_cost_per_trade_usd, "additional_cost_per_trade_usd")
    if cost < 0:
        raise ValueError("additional cost must be non-negative")
    if isinstance(minimum_trade_count, bool) or minimum_trade_count < 1:
        raise ValueError("minimum_trade_count must be positive")
    if isinstance(minimum_positive_months, bool) or minimum_positive_months < 1:
        raise ValueError("minimum_positive_months must be positive")

    metrics_by_model = _need(cross_model, "model_metrics", "cross_model")
    if not isinstance(metrics_by_model, dict) or not metrics_by_model:
        raise ValueError("cross_model.model_metrics must be a non-empty object")
    proxies = []
    for name, metrics in metrics_by_model.items():
        equivalents = _finite(_need(metrics, "trade_equivalents", name), f"{name}.trade_equivalents")
        net = _finite(_need(metrics, "net_usd", name), f"{name}.net_usd")
        stressed = round(net - equivalents * cost, 2)
        status = "blocked_negative_in_sample_net" if net < 0 else (
            "research_only_cost_sensitive" if stressed <= 0 else
            "research_only_requires_independent_validation"
        )
        proxies.append({
            "name": name, "trade_equivalents": equivalents, "net_usd": round(net, 2),
            "session_profit_factor": metrics.get("session_profit_factor"),
            "positive_sessions": metrics.get("positive_sessions"),
            "sessions": metrics.get("sessions"),
            "net_after_hypothetical_additional_cost_usd": stressed,
            "hypothetical_additional_cost_per_trade_usd": cost,
            "status": status, "promotion_eligible": False,
            "limitations": [
                "OHLCV proxy, not an authenticated reproduction of the trader's complete method",
                "same development sample; not untouched out-of-sample evidence",
                "daily/session aggregation is not a trade-level executable portfolio replay",
            ],
        })

    hybrid_models = []
    variants = _need(hybrid, "models", "hybrid")
    if not isinstance(variants, dict):
        raise ValueError("hybrid.models must be an object")
    for name, variant in variants.items():
        metrics = _need(variant, "metrics", name)
        trades = int(_need(metrics, "trades", f"{name}.metrics"))
        if trades < 0:
            raise ValueError(f"{name}.metrics.trades must be non-negative")
        net = _finite(_need(metrics, "net_usd", f"{name}.metrics"), f"{name}.metrics.net_usd")
        positive = int(_need(variant, "months_with_profit", name))
        negative = int(_need(variant, "months_with_loss", name))
        stressed = round(net - trades * cost, 2)
        blockers = []
        if net < 0:
            blockers.append("negative_in_sample_net")
        if trades < minimum_trade_count:
            blockers.append("below_internal_minimum_trade_count")
        if positive < minimum_positive_months:
            blockers.append("below_internal_minimum_positive_months")
        if stressed <= 0:
            blockers.append("non_positive_after_hypothetical_cost_stress")
        if net < 0:
            status = "blocked_negative_in_sample_net"
        elif trades < minimum_trade_count and stressed <= 0:
            status = "research_only_small_sample_and_cost_sensitive"
        elif trades < minimum_trade_count:
            status = "research_only_small_sample"
        elif stressed <= 0:
            status = "research_only_cost_sensitive"
        elif positive < minimum_positive_months:
            status = "research_only_monthly_instability"
        else:
            status = "research_only_requires_independent_validation"
        hybrid_models.append({
            "name": name, "trades": trades, "wins": metrics.get("wins"),
            "losses": metrics.get("losses"), "net_usd": round(net, 2),
            "profit_factor": metrics.get("profit_factor"),
            "win_rate_pct": metrics.get("win_rate_pct"),
            "positive_months": positive, "negative_months": negative,
            "months_observed": positive + negative,
            "top_two_positive_months_share_pct": variant.get("top_two_positive_months_share_pct"),
            "break_even_additional_cost_per_trade_usd": metrics.get("break_even_additional_cost_per_trade_usd"),
            "net_after_hypothetical_additional_cost_usd": stressed,
            "hypothetical_additional_cost_per_trade_usd": cost,
            "status": status, "blockers": blockers, "promotion_eligible": False,
            "limitations": [
                "exploratory in-sample OHLCV proxy, not a complete reproduction of the proprietary strategy",
                "monthly and leave-one-month-out checks are not out-of-sample tests",
            ],
        })

    cases = int(_need(fede_boundary, "cases", "fede_boundary"))
    aligned = int(_need(fede_boundary, "boundary_alignment_pass", "fede_boundary"))
    adjudicated = int(_need(fede_boundary, "manual_adjudications", "fede_boundary"))
    event_rows = int(_need(fede_replay, "input_rows", "fede_replay"))
    ready = int(_need(fede_replay, "ready_specs", "fede_replay"))
    executed = int(_need(fede_replay, "scenarios_executed", "fede_replay"))
    if adjudicated < cases or ready == 0:
        fede_status = "blocked_pending_manual_adjudication_and_numeric_specs"
    elif not bool(fede_replay.get("historical_replay_executed")):
        fede_status = "blocked_pending_historical_replay"
    else:
        fede_status = "replay_completed_requires_oos_validation"
    fede = {
        "status": fede_status, "priority_cases": cases,
        "minute_boundary_alignment_pass": aligned, "manual_adjudications": adjudicated,
        "source_event_rows": event_rows, "ready_execution_specs": ready,
        "historical_scenarios_executed": executed,
        "historical_replay_executed": bool(fede_replay.get("historical_replay_executed")),
        "market_data_quality": fede_replay.get("data_quality", {}),
        "promotion_eligible": False,
        "interpretation": "Boundary alignment verifies timestamp/price mapping only; it does not adjudicate a Fede setup or prove an executable fill.",
    }

    dates = _need(fabio, "valid_filename_dates", "fabio")
    weeks = _need(fabio, "distinct_iso_weeks", "fabio")
    pairs = int(_need(fabio, "valid_same_contract_pairs", "fabio"))
    multiweek = bool(_need(fabio, "multiweek_orderflow_research_ready", "fabio"))
    fabio_result = {
        "status": "multiweek_data_intake_passed_not_strategy_validation" if multiweek else "blocked_insufficient_multiweek_tick_history",
        "files_scanned": fabio.get("files_scanned"), "valid_dated_sessions": len(dates),
        "distinct_iso_weeks": len(weeks), "same_contract_nq_es_pairs": pairs,
        "multiweek_orderflow_research_ready": multiweek, "promotion_eligible": False,
        "interpretation": "One paired NQ/ES tick session supports pipeline testing, not multiweek strategy validation.",
    }

    return {
        "status": "research_only_no_model_promoted", "generated_for": "2026-11-30",
        "instrument": "MNQ", "promotion_eligible": False, "live_trading_authorized": False,
        "screening_heuristics": {
            "additional_cost_stress_usd_per_trade": cost,
            "minimum_trade_count": minimum_trade_count,
            "minimum_positive_months": minimum_positive_months,
            "warning": "Internal research screens only; not source rules, statistical guarantees or proof of profitability.",
        },
        "fede_b2026": fede, "fabio_orderflow": fabio_result,
        "ohlcv_proxy_models": proxies, "hybrid_mixto_variants": hybrid_models,
        "source_provenance": source_hashes or {},
        "global_limitations": [
            "No model is promoted by this gate.",
            "A/B/C OHLCV models are exploratory proxies, not authenticated reproductions of the traders' full methods.",
            "The 132-session sample has already been used during development and is not an untouched holdout.",
            "A positive in-sample net does not establish future profitability.",
            "Real-money execution remains disabled.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# B-2026 model readiness gate — 2026-11-30",
        "",
        "**Overall status:** research only; no model promoted; live trading disabled.",
        "",
        "## Fede B-2026",
        "",
        f"- Status: {report['fede_b2026']['status']}",
        f"- Priority candidates: {report['fede_b2026']['priority_cases']}",
        f"- Minute-boundary alignment: {report['fede_b2026']['minute_boundary_alignment_pass']}/{report['fede_b2026']['priority_cases']}",
        f"- Manual adjudications: {report['fede_b2026']['manual_adjudications']}",
        f"- Ready execution specifications: {report['fede_b2026']['ready_execution_specs']}",
        f"- Historical scenarios executed: {report['fede_b2026']['historical_scenarios_executed']}",
        "",
        report["fede_b2026"]["interpretation"],
        "",
        "## Fabio order-flow",
        "",
        f"- Status: {report['fabio_orderflow']['status']}",
        f"- Valid dated sessions: {report['fabio_orderflow']['valid_dated_sessions']}",
        f"- Distinct ISO weeks: {report['fabio_orderflow']['distinct_iso_weeks']}",
        f"- Same-contract NQ/ES pairs: {report['fabio_orderflow']['same_contract_nq_es_pairs']}",
        "",
        report["fabio_orderflow"]["interpretation"],
        "",
        "## Frozen OHLCV proxy models",
        "",
        "| Proxy | Trade equivalents | Net USD | Net after +1 USD/equivalent | Status |",
        "|---|---:|---:|---:|---|",
    ]
    for model in report["ohlcv_proxy_models"]:
        lines.append(
            f"| {model['name']} | {model['trade_equivalents']:.0f} | "
            f"{model['net_usd']:.2f} | "
            f"{model['net_after_hypothetical_additional_cost_usd']:.2f} | {model['status']} |"
        )
    lines.extend([
        "",
        "The +1 USD cost is a hypothetical sensitivity stress, not a quoted broker fee.",
        "Session profit factor is not trade-level profit factor.",
        "",
        "## Mixto / hybrid C variants",
        "",
        "| Variant | Trades | Win rate | PF | Net USD | Positive months | Net after +1 USD/trade | Status |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ])
    for model in report["hybrid_mixto_variants"]:
        pf = "n/a" if model["profit_factor"] is None else f"{model['profit_factor']:.3f}"
        wr = "n/a" if model["win_rate_pct"] is None else f"{model['win_rate_pct']:.2f}%"
        lines.append(
            f"| {model['name']} | {model['trades']} | {wr} | {pf} | "
            f"{model['net_usd']:.2f} | {model['positive_months']}/{model['months_observed']} | "
            f"{model['net_after_hypothetical_additional_cost_usd']:.2f} | {model['status']} |"
        )
    lines.extend([
        "",
        "The +1 USD/trade calculation is a sensitivity test; original source-report cost assumptions are unchanged.",
        "The positive C-rejection result is small, concentrated and cost-sensitive; it is not a demonstrated edge.",
        "",
        "## Screening policy",
        "",
        f"- Additional-cost stress: {report['screening_heuristics']['additional_cost_stress_usd_per_trade']:.2f} USD/trade.",
        f"- Internal sample screen: at least {report['screening_heuristics']['minimum_trade_count']} trades.",
        f"- Internal stability screen: at least {report['screening_heuristics']['minimum_positive_months']} positive months.",
        "- Untouched out-of-sample data and prospective demo validation remain mandatory.",
        "",
        report["screening_heuristics"]["warning"],
        "",
        "## Decision",
        "",
        "**Do not promote Fede, Fabio or Mixto to real-money operation.**",
        "Next evidence gates: manual source-backed adjudication of Fede's seven priority cases and additional licensed dated-contract NQ/ES tick sessions for Fabio.",
        "",
        "No data was purchased, no broker was connected, and no orders were sent.",
        "",
    ])
    return "\n".join(lines)


def load_inputs():
    loaded, hashes = {}, {}
    for name, path in INPUTS.items():
        if not path.is_file():
            raise FileNotFoundError(f"required report not found: {path}")
        loaded[name] = json.loads(path.read_text(encoding="utf-8"))
        hashes[name] = _hash(path)
    return loaded, hashes


def main() -> int:
    data, hashes = load_inputs()
    report = build_readiness_report(
        data["cross_model"], data["hybrid"], data["fabio"],
        data["fede_replay"], data["fede_boundary"], source_hashes=hashes,
    )
    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    OUTPUT_MD.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "promotion_eligible": report["promotion_eligible"],
        "live_trading_authorized": report["live_trading_authorized"],
        "fede": report["fede_b2026"]["status"],
        "fabio": report["fabio_orderflow"]["status"],
        "hybrid": [
            {"name": x["name"], "trades": x["trades"], "net_usd": x["net_usd"],
             "net_after_plus_1_usd": x["net_after_hypothetical_additional_cost_usd"],
             "status": x["status"]}
            for x in report["hybrid_mixto_variants"]
        ],
        "outputs": [str(OUTPUT_JSON), str(OUTPUT_MD)],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
