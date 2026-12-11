"""M1 only: causal leg-origin sensitivity, not a selected source path."""
from datetime import datetime,timedelta
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_2026_model_review_contract import SHARED,SPECIFIC

PUBLIC=ROOT/"reports/fede_2026_m1_path_scope_section271_2026-12-10.json"
def review(bars,cut,side,anchors):
    if type(side) is not int or side not in (-1,1) or not bars:
        raise ValueError("Invalid scope")
    step=timedelta(minutes=1)
    if cut.utcoffset() is None or bars[-1]["timestamp"]+step!=cut or any(
        b["timestamp"]!=bars[0]["timestamp"]+i*step for i,b in enumerate(bars)):
        raise ValueError("Exact contiguous completed prefix required")
    gaps=[]
    for g in detect_fvgs(bars,1):
        if g.direction!=-side:continue
        i=g.created_index
        wick=next((j for j in range(i+1,len(bars)) if
            side*((bars[j]["high"] if side==1 else bars[j]["low"])-(g.upper if side==1 else g.lower))>0),None)
        close=next((j for j in range(i+1,len(bars)) if
            side*(bars[j]["close"]-(g.upper if side==1 else g.lower))>0),None)
        if wick!=len(bars)-1 and close!=len(bars)-1:continue
        gaps.append(dict(triplet_start=bars[i-2]["timestamp"].isoformat(),
            formation_bar=bars[i]["timestamp"].isoformat(),available_at=(bars[i]["timestamp"]+step).isoformat(),
            first_wick_at=(bars[wick]["timestamp"]+step).isoformat() if wick is not None else None,
            first_close_at=(bars[close]["timestamp"]+step).isoformat() if close is not None else None,
            wick_now=wick==len(bars)-1,strict_close_now=close==len(bars)-1))
    scopes={}
    for label,a in anchors.items():
        if not bars[0]["timestamp"]<=a<cut or (a-bars[0]["timestamp"])%step:
            raise ValueError("Invalid anchor")
        counts={}
        for field in ("triplet_start","formation_bar","available_at"):
            included=[g for g in gaps if datetime.fromisoformat(g[field])>=a]
            counts[field]=dict(wick_now=sum(g["wick_now"] for g in included),
                close_now=sum(g["strict_close_now"] for g in included),
                either_now=len(included))
        scopes[label]=dict(anchor=a.isoformat(),counts=counts)
    return dict(gaps=gaps,scopes=scopes,source_anchor=None,source_gap=None,source_path_clear=None,
        execution_authorized=False,trade_signal=False)
def build():
    origin=datetime(2026,8,17,7,30,tzinfo=NY);cut=origin+timedelta(minutes=123)
    anchors={"prefix":origin,"first_high_breach":origin+timedelta(minutes=115),
        "second_high_reference":origin+timedelta(minutes=117),
        "local_leg_comparator":origin+timedelta(minutes=119),
        "opening":origin+timedelta(minutes=120),
        "after_open_first_minute":origin+timedelta(minutes=121)}
    # The labels are engineering references from the existing crosschecks.
    # No assertion that any of these is Fede's selected origin.
    syms={}
    for sym in ("NQ","MNQ"):
        raw=contiguous(load(DATA.with_name(sym+"_1m_sample.csv")),origin,123)
        if raw is None:raise ValueError("Missing source comparator prefix")
        syms[sym]=review(raw,cut,-1,anchors)
    files=["reports/fede_2026_source_example_path_crosscheck_2026-12-08.json",
        "reports/fede_2026_m1_swing_identity_review_2026-12-09.json",
        "reports/fede_2026_source_case_review_matrix_2026-12-08.json",
        "reports/fede_ninjatrader_full_bridge_section267_2026-12-10.json",
        "FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md"]
    case=json.loads((ROOT/files[2]).read_text(encoding="utf-8"))["cases"]["M1"]
    bridge=json.loads((ROOT/files[3]).read_text(encoding="utf-8"))
    fields=SHARED+SPECIFIC["M1"]
    if set(case["fields"])!=set(fields) or any(case["fields"][f]["decision_time_assertion"] is not None for f in fields):
        raise ValueError("Source adjudication changed; re-review")
    return dict(source_id="IzV6U0RjU7k",source_passages=["09:32-10:43","19:11-19:46"],
        input_hashes={f:sha256((ROOT/f).read_bytes()).hexdigest() for f in files},
        case_date="2026-08-17",cut=cut.isoformat(),symbols=syms,
        source_blockers={f:case["fields"][f]["remaining_blocker"] for f in fields},
        bridge_source_conditions_unresolved=bridge["m1_source_conditions_unresolved"],
        bridge_review_records=bridge["m1_review_candidates"],bridge_abstentions=bridge["m1_review_abstentions"],
        anchors_are_retrospective_geometry_not_selection_assertions=True,
        source_path_not_target_path=True,source_feed_authenticated=False,source_assertions_added=0,
        execution_authorized=False,trade_signal=False,signals=0,backtest_trades=0)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({s:{k:v["counts"] for k,v in x["scopes"].items()} for s,x in r["symbols"].items()},indent=2))
