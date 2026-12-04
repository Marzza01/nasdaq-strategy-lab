"""Compare three earlier same-sweep variants without future outcomes or author labels."""
from pathlib import Path
from types import SimpleNamespace
import json
import pandas as pd
from fede_full_session_data import load_symbol
from fede_b2026_poi_evidence import build_event
from fede_b2026_full_session_targets import candidate_levels
from fede_b2026_decision_mitigation_audit import compare_path

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
OUT=R/"fede_oct07_early_poi_target_review_2026-12-03.json"

def build(raw,opening,pre):
    if pre['trading_date']!='2026-10-07' or pre['window']!='ny_am_0930_1100' or pd.Timestamp(pre['context_available_at'])>pd.Timestamp(opening['start']):raise ValueError('invalid prewindow reference')
    m=raw.set_index("timestamp_local").sort_index()
    variants=[a for a in opening["inversions"] if a["direction"]==-1 and a["available_et"][11:16] in ("09:38","09:39")]
    if len(variants)!=3:raise ValueError("unexpected early cohort")
    result=[]
    for a in variants:
        cut=pd.Timestamp(a["available_et"])
        event=dict(event_id="oct07-0934-local-"+str(a["tf"])+"m",sweep_group_id="oct07-0934-local",trading_date="2026-10-07",candidate_trade_direction="short",penetration_available_at_et="2026-10-07T09:34:00-04:00",reclaim_available_at_et="2026-10-07T09:34:00-04:00",ifvg_available_at_et=cut.isoformat())
        contacts,summary=build_event(m,event)
        qualifying=[z for z in contacts if z["direction_aligned"] and z["formed_before_penetration_bar"] and not z["prior_far_edge_reached"] and not z["prior_tf_body_close_beyond"] and z["first_later_directional_exit_close_et"] and not z["first_opposite_close_from_contact_et"]]
        past=raw.loc[(raw.trading_date.astype(str)=="2026-10-07")&(raw.timestamp_local<cut)].copy()
        past["_utc"]=past.timestamp_utc
        stub=SimpleNamespace(trading_date="2026-10-07",window="ny_am_0930_1100",ifvg_available_at=cut.isoformat(),structural_ifvg_direction=-1,inversion_close=a["close"],prev_day_complete=pre["prev_day_complete"],prev_week_complete=pre["prev_week_complete"],prev_day_low=pre["prev_day_low"],prev_week_low=pre["prev_week_low"])
        if float(past.close.iloc[-1])!=a["close"]:raise ValueError("close mismatch")
        targets={}
        for width in (1,2):
            levels,_,post=candidate_levels(stub,past,pivot_width=width,decision_only=True)
            if not post.empty:raise ValueError("future window data")
            targets[str(width)]=dict(levels=levels,nearest_path=compare_path(past.set_index("timestamp_local"),a["tf"],levels[0]["target_proxy_price"]) if levels else None)
        result.append(dict(event_id=event["event_id"],variant=a,summary=summary,qualifying_poi_geometry=qualifying,targets=targets,manual_bias=None,manual_model=None,manual_target=None,source_validated=False,eligible_for_backtest=False))
    return result

def main():
    raw=load_symbol("MNQ")[0]
    opening=json.loads((R/"fede_oct07_opening_opportunity_review_2026-12-03.json").read_text())
    pre=pd.read_csv(R/"fede_daily_bias_review_264.csv",keep_default_na=False)
    selected=pre[(pre.trading_date=="2026-10-07")&(pre.window=="ny_am_0930_1100")]
    if len(selected)!=1:raise ValueError("ambiguous prewindow")
    rows=build(raw,opening,selected.iloc[0].to_dict())
    OUT.write_text(json.dumps(rows,indent=2)+chr(10),encoding="utf-8")
    for a in rows:
        print(a["event_id"],len(a["qualifying_poi_geometry"]),[(w,len(r["levels"]),r["levels"][0]["target_proxy_price"] if r["levels"] else None,r["nearest_path"]) for w,r in a["targets"].items()])
if __name__=="__main__":main()
