# Methodology context integration - 2026-12-03

## VERIFIED - Fabio observed NQZ6 context

The new developing-profile timeline uses only actual prints available before each closed 5m candle boundary on 2026-11-09, 09:30-16:00 ET. All 78 candles have observed minute coverage (not proof of feed completeness). Cumulative profile and candle profile are distinct. Each cumulative profile is updated with new price-level executed volume, with exact conservation. Direct raw-print anchored profiles at 10:00, 12:00 and 16:00 reconcile 18/18 measurements (volume, delta, POC, VAL, VAH, VWAP) with the incremental implementation. Final session: 526348 contracts, delta -1302, POC 27940, VAL 27799.50, VAH 28087.50.

Strict three-way candle alignment appears in 41/78 bars. Strict simultaneous POC/VAL/VAH migration of the developing session profile is up on 3/78 bars, mixed or flat on 74/78, initial on 1/78. None of the 41 aligned candles shares strict developing-session migration in its direction. This is not evidence against Fabio's strategy: cumulative and candle measurements describe different horizons, and the strict conjunction is an engineering descriptor. Close is above developing value on 20/78 bars, inside or at its boundaries on 58/78, below on 0/78. A close outside value does not establish acceptance. No IVB, bias, regime, Big Trades, Effort, passive absorption, entry, P&L or trade inferred. One session only.

## VERIFIED - Fede candidate structure evidence

The new swing review reconstructs 42 variant/timeframe/width combinations (7 variants, 6 unique sweeps, 15m/60m/240m, widths 1 and 2). Current session plus five prior observed sessions, completed full-duration candles only. Pivot candidates are strict unique extrema, confirmed only after right-hand candles close; gaps split segments. Last two confirmed highs and lows are available separately before the penetration candle and at the IFVG. For October 7 the 15m 1x1 low 31144.25 is available at decision while the 2x2 sequence has not confirmed that low; recent candidate lows differ. In five of seven variants, 4H 2x2 lacks two confirmed highs or lows within this limited construction. No automatic selection of protected/external swings, structure or Daily Bias.

## PROVISIONAL / PENDING

The strict migration conjunction, pivot widths, segment handling and horizon are research conventions, not exact source rules. Fede's original visual examples and Fabio's IVB/management lessons were not newly accessed or verified in this increment. Source extraction remains pending; matrix status categories unchanged, implementation links updated. Fabio's multi-day tick coverage remains one session. These tools permit more coherent visual/source review, not economic testing. Existing negative proxy results unchanged; no new backtest, optimization, mixed strategy or live execution.

Reproduce:
- .venv/Scripts/python.exe fabio_developing_profile_timeline.py
- .venv/Scripts/python.exe fede_htf_swing_review.py
