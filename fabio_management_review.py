"""Model-separated manual management review. No fills, order placement or P&L."""
from pathlib import Path
from math import isfinite
import json
import pandas as pd

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_management_review_2026-12-03.json"
MODELS={
 "drift":dict(source="IQCapital interview HUYBdYnXUNc; archived FABIO_SOURCE_RULEBOOK_2026-12-01.md",
   observed=["trailing behind relevant aggression","risk-to-zero after confirmed absorption/second box in example","no partials in this NQ model"],
   required=["regime","aggression_reference","box_configuration","risk_to_zero_trigger","trailing_reference"]),
 "candle_profile":dict(source="IQCapital interview HUYBdYnXUNc; archived FABIO_SOURCE_RULEBOOK_2026-12-01.md",
   observed=["stop beyond relevant value area","1:1 example, sometimes 1:2 with absorption","wait for realignment after take profit"],
   required=["regime","value_area_reference","target_multiple_evidence","realignment_rule"]),
 "balance":dict(source="IQCapital interview HUYBdYnXUNc and Orderflow Guide Pz8f0wWW12M; archived rulebook",
   observed=["balance edge and opposing aggression","avoid against accepted value outside balance"],
   required=["regime","balance_reference","rejection_reference","invalidation_reference","target_reference"])
}


def check_stop_change(direction,entry,old_stop,new_stop,reference_available,decision,reference_note):
    # Engineering safety check only, not a source trailing trigger.
    if type(direction) is not int or direction not in (-1,1):
        raise ValueError("direction must be +1/-1")
    vals=[float(x) for x in (entry,old_stop,new_stop)]
    if not all(isfinite(x) and x>0 and abs(x*4-round(x*4))<1e-8 for x in vals):
        raise ValueError("finite positive tick-aligned levels required")
    a,b=map(pd.Timestamp,(reference_available,decision))
    if a.tzinfo is None or b.tzinfo is None or a>b:
        raise ValueError("reference must be known at decision")
    if not isinstance(reference_note,str) or not reference_note.strip():
        raise ValueError("explicit reference evidence required")
    if (vals[2]-vals[1])*direction<0:
        raise ValueError("stop loosening rejected by engineering guard")
    return dict(stop_change_points=direction*(vals[2]-vals[1]),
        at_or_beyond_entry=direction*(vals[2]-vals[0])>=0,
        note="price geometry only; no guarantee of break-even after costs or fill",
        source_trigger_verified=False,eligible_for_trade_signal=False)


def empty_review(model):
    m=MODELS[model]
    return dict(model=model,source=m["source"],source_described_examples=m["observed"],
        model_specific_evidence={k:None for k in m["required"]},
        entry=None,initial_stop=None,target=None,stop_changes=[],source_example_verified=False,
        status="needs_original_management_evidence",eligible_for_backtest=False,live_authorized=False)


def main():
    r=[empty_review(k) for k in MODELS]
    OUT.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("Fabio management templates",len(r),"validated",0)
if __name__=="__main__":main()
