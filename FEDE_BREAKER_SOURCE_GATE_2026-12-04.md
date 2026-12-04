# Fede Breaker source gate

Date: 2026-12-04

## Primary-supported partial definition

The 2024 Unicorn/IFVG primary video (o--7Hb4dloA; 500 Spanish original auto-caption cues) supports a Breaker as the exact block/area where price previously broke structure and which often acts as a rejection area. Fede warns not to use any Breaker indiscriminately: a block can overlap an FVG and still not be relevant.

In that historical Unicorn sequence, price touches the Breaker area with FVG confluence; execution looks for a lower-timeframe IFVG with one clear gap on the path toward liquidity. This is a confluence description, not a deterministic detector.

## Cross-source limits

- Day31 and Day38 list FVG, OB and Breaker as distinct POI choices.
- Day44 shows a Forex reaction to a Breaker but does not define its lifecycle.
- The third-party 2024 course-text mirror describes a broken-OB/opposite-side-retest concept. That remains secondary and is not promoted to a primary rule.

## Engineering inventory

The existing six-event OB/Breaker audit contains 42 zone geometries, 56 anchor variants and 24 strict-close-then-later-overlap geometry observations. There are zero source-adjudicated Breakers. None of these geometric cases is labeled a Breaker.

## Still unresolved

Qualifying swing, close-versus-wick qualification, exact zone boundary, relation to the last opposing candle/OB, retest depth/acceptance, invalidation, mitigation, expiry, objective relevance criteria and definitive-2026 applicability remain open.

## Gate

Keep Breaker, OB and CISD detectors disabled. FVG overlap alone never qualifies a Breaker. No trade signals, backtest trades, P&L or live orders are generated.

## Verification

Run python -m unittest test_fede_breaker_source_gate test_fede_unicorn_breaker_primary_review test_fede_b2026_ob_breaker_lifecycle_audit.
