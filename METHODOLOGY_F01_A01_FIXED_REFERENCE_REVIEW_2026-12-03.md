# F01 / A01 causal review exercises - 2026-12-03

## A01: fixed value reference

Using real NQZ6 prints on 2026-11-09, fix the 09:30-10:00 ET cash-session volume profile as a demonstration reference, not a Fabio rule or confirmed balance. VAL 27481.25, POC 27540, VAH 27763. Subsequent 72 completed 5m candles evaluated against the unchanged reference: 70 closes above, 2 inside, 0 below. Volume 422036, delta -3710. The last reference candle closes above its own VAH; therefore the first subsequent return inside at 10:05 is counted correctly, not silently initialized as inside. At 10:05 close 27761.50, 5488 contracts above and 9028 inside; at 10:15 close 27811.25, 9854 above and 279 inside. A price excursion, close, or volume allocation does not establish acceptance, balance or a failed auction under Fabio's discretionary method. No trade generated. Same single tick session as before. The choice of 30 minutes is an engineering demonstration, not an IVB or ORB implementation.

## F01: paired daily/HTF chart review

Six primary cases, each with distinct prewindow and IFVG decision pages (12 pages; 48 panels). Daily, 4H, 1H and 15m history uses completed bars only; full-duration intraday candles only, no shortened 4H bars. Display horizons up to 20 daily / 30 4H / 36 1H / 36 15m bars, chosen for readability, not source rules. Session gaps compressed; each panel auto-scales independently. Separate cutoff pages avoid showing the later decision on the prewindow page. The earlier page does not link to the decision page; the index lists both. This is not a blind review system. The underlying source data is local MNQ. Not an original-author chart. Prior-week OHLC is already in the prior evidence packet; no weekly candlestick panel in this exercise.

October 7: prior daily close 31501.50; prewindow last 4H close 31358.75, 1H close 31259, 15m close 31234. At decision, last full 4H and 1H both close 31237.75, last 15m close 31219. These observations do not establish external structure, direction or a valid setup. All manual biases remain null. The earlier alternative September 25 IFVG remains separate from this primary six-case cohort. No original video frames newly retrieved. HTML/SVG structure checked, no browser visual rendering verified.

## Tracker and restrictions

F01 and A01 remain in_progress. The original-source visual blocker and multi-session tick blocker persist. New search results for Fede were mostly third-party notes/course copies; no authenticated primary written explanation adopted. Fabio live-session publisher video https://www.youtube.com/watch?v=tvERE-Beu2U (2025-09-21) identified; retrieved alternate transcript pages exposed summaries rather than the actual transcript, so no new rule was adopted. No new backtest, P&L, optimization, model promotion, live orders or paid data. Reproduce using .venv/Scripts/python.exe fabio_fixed_value_review.py and fede_daily_bias_chart_pair.py. Open reports/fede_daily_bias_chart_pair/index.html.
