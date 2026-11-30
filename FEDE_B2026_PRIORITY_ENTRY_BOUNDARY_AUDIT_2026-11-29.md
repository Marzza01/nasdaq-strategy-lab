# Fede B-2026: prioridad de entrada y alineación de barras

Date: 2026-11-29

## Result

**PASS**

The seven visual-priority cases were cross-checked against the local MNQ
1-minute bar-start dataset.

| Check | Result |
|---|---:|
| Priority cases inspected | 7 |
| Candidate timestamp has a 1m bar | 7/7 |
| Previous 1m bar available | 7/7 |
| Next 1m bar available | 7/7 |
| Source IFVG inversion close equals prior 1m close | 7/7 |
| Complete remaining strategy-window path | 7/7 |
| Distinct date/window groups | 6 |
| Manual adjudications | 0 |
| Historical trades replayed | 0 |

For each case, the source field **ifvg_inversion_close** exactly matches the
previous minute bar's close at the stated IFVG availability boundary. The next
minute's open is also available for a separately labeled research-assumption
scenario.

## Same-window priority conflict

The two 2026-09-25 NY-AM cases share the same date and strategy window. They
remain separate evidence candidates, not two approved trades. The one-trade-
per-window rule requires their chronological priority to be resolved manually.
The audit does not select either candidate.

## Interpretation

This is a timestamp/price-boundary integrity check only. It supports the
technical mapping of an IFVG close to the prior 1-minute bar close. It does not
confirm that the visual setup is valid, that the IFVG is a source-authorized
entry, or that a fill would have been available at that price.

No stop, target, break-even trigger, sizing, commission-adjusted P&L, or
profitability is inferred. The 1-minute OHLCV series cannot reconstruct
intrabar order, spread, queue position, latency, or quote-aware fills. The
provider's dated-contract/rollover convention also remains undocumented.

## Reproducibility

- py -3 fede_b2026_priority_entry_boundary_audit.py
- py -3 -m unittest test_fede_b2026_priority_entry_boundary_audit -v

Machine-readable evidence:

- reports/fede_b2026_priority_entry_boundary_audit_2026-11-29.csv
- reports/fede_b2026_priority_entry_boundary_audit_2026-11-29.json

The audit status is PASS for data-boundary alignment, not strategy validation.
## Verification

- Focused boundary-audit tests: 5/5 pass.
- Full repository suite: 564/564 tests pass.
- Re-running the audit reproduces the 7/7 boundary matches.
