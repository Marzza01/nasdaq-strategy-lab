# Fabio ES auction/profile observation

Date: 2026-12-04

## Purpose

The sample archive contains executed ESZ6 ticks as well as NQZ6 ticks. The cash-session developing-profile calculation is instrument-generic for ES/NQ tick-size-compatible index contracts. This addition allows an independent ES profile observation without transferring Fabio's Nasdaq-only drift model to ES.

## Scope

- ESZ6 only, 2026-11-09, 09:30-16:00 ET, five-minute completed bars.
- Developing profile and each interval's executed volume/delta are measured against the prior completed developing value area.
- Volume and delta partitions must reconcile; reference timestamps must precede decision timestamps.
- Manual bias, regime and acceptance fields remain blank.
- No ES strategy, NQ/ES SMT, cross-market confirmation, acceptance threshold or trade signal is inferred.

## Source limitations

Fabio's Orderflow Guide gives a qualitative definition of acceptance outside value based on both price and volume, but no numeric duration/volume threshold. It states his intraday drift model was tested on Nasdaq; the ES observation therefore does not validate or broaden that strategy.

## Verification

Run python -m unittest test_fabio_es_auction_profile_observation test_fabio_developing_profile_timeline.DevelopingTimelineTests.test_es_profile_measurement_is_supported_without_changing_strategy_scope.

