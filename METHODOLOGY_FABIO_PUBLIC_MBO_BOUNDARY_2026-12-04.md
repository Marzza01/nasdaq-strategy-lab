# Fabio A09: trade-only import boundary

[Public NQU6 MBO excerpt](https://ticksstart.com/data/nq-mnq/) (100 displayed
records at 13:30 UTC on August 24, 2026): 11 trades total 17 contracts and
signed aggressor delta -3; 16 passive fills total 16 contracts. Counting
both action types would inflate apparent volume to 33. The final displayed
event is truncated. That does not show an inconsistency in the full feed.
[Action and side definitions](https://databento.com/docs/schemas/mbo).

The regression uses synthetic rows preserving aggregate counts, not a
copy of the vendor tape. The strict trade-only converter rejects mixed
input without publishing partial output. An explicitly filtered T-only
slice retains all 11 trades even with repeated timestamps and sequence.
Passive fills remain separate. This is not general raw MBO support, new
usable tick history, or an IVB or Effort validation. A09 remains in progress.
