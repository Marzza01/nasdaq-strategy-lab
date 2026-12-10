"""Pixel-space diagnostic of two historical rectangles; not recovered OHLC."""
from datetime import datetime,timedelta,timezone
from itertools import product
from hashlib import sha256
from pathlib import Path
import json
from fede_bpr_geometry_review import review_pair
from fede_vpr_cross_source import PUBLIC as PARENT,FRAMES
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_vpr_pixel_geometry_section210_2026-12-10.json"
# Approximate y positions on enlarged crop (3x after scaling to 1649x928).
# Price increases as y decreases. Coordinates are not market quotes.
MEASUREMENTS={"first_high_y":405,"third_low_y":277,"fifth_high_y":497,
 "inversion_close_y":624,"narrow_upper_y":277,"narrow_lower_y":329}
TOLERANCE=6

def diagnostic(m,tolerance):
    if set(m)!=set(MEASUREMENTS) or type(tolerance) is not int or tolerance<0 or any(type(v) is not int for v in m.values()):
        raise ValueError("Explicit integer pixel measurements required")
    a,b,c,d,u,l=(m[k] for k in MEASUREMENTS)
    variants=[]
    for aa,bb,cc,dd,uu,ll in product(*[(x-tolerance,x+tolerance) for x in (a,b,c,d,u,l)]):
        # Construct an artificial valid OHLC witness for the three extrema
        # used by review_pair. Other fields are arbitrary, not extracted OHLC.
        t=datetime(2000,1,1,tzinfo=timezone.utc)
        ranges=[(-aa-80,-aa),(-aa-30,-bb+40),(-bb,-bb+150),
                (min(-dd-20,-bb-20),max(-bb+120,-dd)),(-cc-50,-cc)]
        bars=[dict(timestamp=t+timedelta(minutes=3*i),open=lo,high=hi,low=lo,close=hi)
              for i,(lo,hi) in enumerate(ranges)]
        r=review_pair(bars=bars,timeframe_minutes=3,as_of=t+timedelta(minutes=15),first_index=2,second_index=4)
        lo=max(-aa,-cc);hi=-bb
        matches=r["status"]=="opposing_fvg_overlap" and (r["overlap_lower"],r["overlap_upper"])==(lo,hi)
        variants.append({"detector_agrees":matches,"intersection_width":hi-lo,
             "narrow_width":uu*-1-(-ll),"narrow_lower_edge_above_intersection":lo*-1-ll,
             "inversion_beyond_far_edge":dd>aa})
    return {"corner_variants":len(variants),"detector_agreement_count":sum(x["detector_agrees"] for x in variants),
       "intersection_width_range_px":[min(x["intersection_width"] for x in variants),max(x["intersection_width"] for x in variants)],
       "narrow_width_range_px":[min(x["narrow_width"] for x in variants),max(x["narrow_width"] for x in variants)],
       "narrow_lower_edge_above_intersection_range_px":[min(x["narrow_lower_edge_above_intersection"] for x in variants),max(x["narrow_lower_edge_above_intersection"] for x in variants)],
       "body_inversion_robust":all(x["inversion_beyond_far_edge"] for x in variants)}

def build():
    parent=json.loads(PARENT.read_text(encoding="utf-8"))
    if parent["semantic_equivalence_confirmed"] or parent["source_detector_authorized"]:raise ValueError("Unexpected promotion")
    d=ROOT/"data/derived/fede_full_session/context209"
    hashes={k:sha256((d/(k+".jpg")).read_bytes()).hexdigest() for k in ("rg_8","rg_12","ien_8")}
    if any(h!=FRAMES[k] for k,h in hashes.items()):raise ValueError("Frame mismatch")
    return {"parent_sha256":sha256(PARENT.read_bytes()).hexdigest(),"frame_hashes":hashes,
       "crop_transform":{"rescale":[1649,928],"ien_8_crop_xywh":[850,275,135,325],"enlarge":3},
       "manual_pixel_measurements":MEASUREMENTS,"assumed_tolerance_enlarged_px":TOLERANCE,
       "diagnostic":diagnostic(MEASUREMENTS,TOLERANCE),
       "interpretation":{"market_case":"SPX500USD OANDA 2023-12-14","chart_minutes":3,
          "candidate_bar_labels":["09:39","09:42","09:45","09:48","09:51"],
          "conditional_completed_bar_availability":{"first_fvg":"09:48","inversion":"09:51","opposing_gap":"09:54"},
          "same_case_not_independent":True,"initial_inversion_precedes_opposing_gap_availability":True,
          "narrower_rectangle_matches_full_intersection":False,"geometry_scope":"one local candidate pair, not exhaustive; approximate pixel-space extrema",
          "source_selected_pair":None,"actual_ohlc_recovered":False,"source_clock_certified":False},
       "source_vpr_equivalence":None,"source_detector_authorized":False,"execution_authorized":False,"source_assertions_added":0,"backtest_trades":0}
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
