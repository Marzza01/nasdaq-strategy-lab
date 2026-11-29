# Offline Fede B-2026 manual review console - 2026-11-29

## What was added

A local human-review console for the seven priority cases. It displays each v2 SVG and the 24 manual adjudication fields, grouped by day/HTF context, liquidity/POI, setup/IFVG, execution/risk, and source evidence. It does not calculate or prefill any decision labels.

## Open

The easiest way is to double-click ABRIR_REVISION_FEDE_B2026.cmd in the project folder. It regenerates the page and opens it in the default browser.

The generated page is:

    reports/fede_b2026_review_console/index.html

It works locally without internet, a server, API access, or credentials. Keep the reports folder structure intact so the relative SVG paths continue to work.

## Review workflow

1. Review each chart against Fede's definitive 2026 strategy dated 2026-08-27. The 2025 material is secondary.
2. Complete only fields supported by evidence. Use unclear, not_applicable, needs_source, or inconclusive when appropriate. Do not guess.
3. Record the primary source video timestamp and reviewer notes for every final adjudication.
4. A draft is saved in browser local storage when available. Download the JSON backup periodically so progress does not depend on browser storage.
5. Export the CSV and save it as reports/fede_b2026_manual_adjudication_completed.csv.

## Validation

Double-click VALIDAR_REVISION_FEDE_B2026.cmd, or run:

    py -3 fede_b2026_review_validation.py reports/fede_b2026_manual_adjudication_completed.csv

Validation rules:

- adjudicated_valid requires a source timestamp, confidence, notes, opportunity model, entry trigger, stop reference, and take-profit rule.
- adjudicated_invalid requires a source timestamp, confidence, and notes.
- opportunity_model=no_trade requires no_trade_reason.
- pending, needs_source, and inconclusive do not pass the gate.
- Duplicate IDs, missing/extra events, invalid categorical values, and changed/missing chart paths are rejected.

A complete validation only means the seven cases have documented adjudications consistent with the template. It does not demonstrate profitability or authorize live trading. Rules, fills/costs, and an untouched chronological holdout still need validation.

## Methodological safety

The console is an annotation tool, not a classifier. The seven cases remain unadjudicated until a reviewer completes and exports the form. No B-2026 backtest has been created and no strategy status has been changed.
