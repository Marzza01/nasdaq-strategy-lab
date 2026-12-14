# Prewindow review and intake guard - 2026-12-03

F01: selection based only on date/window and complete prewindow context from full 264-row manifest, 256 eligible. Deterministic SHA-256 seed f01-context-review-2026-12-03-v1; three from each window. Not selected using later IFVG or P&L; not an untouched holdout and dates visible. Six separate pages with five completed-bar panels; no future event identifiers in titles. All 30 panels rendered in Chrome and visually inspected. Current developing daily/weekly candles excluded; time gaps compressed and scales independent. Short weekly history in early June especially limits inference. Observations below are chart descriptions, not source-validated bias or swing labels.

| Case | Cutoff ET | Observations |
|---|---|---|
| 01 | Oct 22 08:00 | Large prior weekly decline; daily rebound after decline; 4H and 1H decline, recent 15m recovery. |
| 02 | Jun 17 08:00 | Three prior observed weeks; daily recovery then red candle; 4H advance then pause, lower-timeframe pullback. |
| 03 | Jun 5 08:00 | Only one prior observed week; daily advance then two red candles; 4H pullback, 1H decline and sideways, 15m rebound then decline. |
| 04 | Oct 19 09:30 | Weekly/daily decline; 4H decline and rebound; 1H recovery and sideways, 15m recovery. |
| 05 | Oct 20 09:30 | Weekly decline and daily rebound; 4H decline then sideways; 1H decline, 15m recent bounce. |
| 06 | Jul 1 09:30 | Prior weekly decline; daily and 4H recovery; 1H and 15m recent decline. |

F01 remains in progress; no source-selected external range, POI or bias. These six observations are a separate exploratory cohort, not six validated trading setups.

A09: hardened fabio_multiday_intake.py minimum gate. Before, valid pairs could be multiple contracts on the same day, with unmatched data contributing another ISO week, or sparse prints could count as valid pairs. Now require distinct ISO weeks containing matching dated NQ/ES contract pairs, each with 390 observed NY cash-session minutes. Retain earlier basic file-validity field separately. Empty files rejected explicitly. Ordinary session convention excludes early closes from this minimum gate; does not prove exchange feed completeness, rights, or sufficiency. New synthetic regression checks verify the false positive and correct gate. Existing real data still one date. Rechecked https://ticksstart.com/data/nq-mnq/ on Dec 3: vendor states free samples paused until Dec 5; no registration, email, download or purchase. Historical Futures Data still offers the existing Nov 9 pack, no confirmed new free raw NQ sessions. A09 remains pending acquisition. No backtest, P&L, optimization or live execution.

Reproduce: project venv, fede_prewindow_blind_review.py. Report gallery reports/fede_prewindow_blind_review/index.html. Tests test_prewindow_and_intake_gate.py. Tracker 19 in progress, one pending, eight blocked, zero completed.
