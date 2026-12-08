# Fede F01: HFD input to chronology regression

The same synthetic 10-second OHLCV and trade count reconcile for two files that differ only in the order of two rows at the same feed-receive timestamp. Only one ordering shows a strict first return inside the level; both close exactly at the level, which is not a recovery close. The regression checks extraction across one-row batches, exact bar reconciliation and retention of source order and nanosecond timestamps.

This demonstrates intake-to-chronology compatibility, not execution-time authentication. Use source feed order for tied rows but do not record a unique exchange execution time for either row. No historical candidate was adjudicated. The October 14 case still requires ticks from the correct contract and date or original replay. F01 stays active; no signal, trade or backtest was generated. See HFD_MNQ_TICK_INTAKE_2026-12-05.md and test_hfd_fede_chronology_handoff.py.
