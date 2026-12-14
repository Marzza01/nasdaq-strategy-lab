# Fabio auction acceptance causal guard

Date: 2026-12-04

## Source boundary

Fabio's Orderflow Guide describes out-of-balance conditions as acceptance of both price and volume outside VAH/VAL. A failed break that returns inside value is discussed as a hook/fakeout with order-flow confirmation. The source does not provide a numeric minimum duration or volume threshold.

## What the guard verifies

The 5-minute NQZ6 2026-11-09 review compares each completed interval's executed prints with the **previous completed developing-profile value area**. It verifies that:

- above / inside-or-at / below volume partitions sum to total interval volume;
- the corresponding delta partitions sum to interval delta;
- the reference profile is strictly earlier than the interval decision;
- prefix results are invariant to future ticks;
- manual acceptance and regime fields remain blank.

## What it does not infer

A close outside value is not automatically called accepted. The descriptive count of outside closes with a majority of volume still inside is not a Fabio threshold. No failed-auction, balance, out-of-balance or trend regime is assigned. One NQ session is not multi-session validation.

## Verification

Run python -m unittest test_fabio_auction_acceptance_review test_fabio_developing_profile_timeline.
