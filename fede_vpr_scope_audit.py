"""Bounded historical pixel inventory and static 2026 dependency audit."""
import ast,json,re
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from datetime import datetime,timedelta
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_b2026_review_schema import FIELDS
from fede_vpr_cross_source import FRAMES
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_vpr_scope_section211_2026-12-10.json"
# Manually sampled on ien_12 and ien_16, crop=220:420:950:300, enlarged 3x.
# y increases downwards; these are approximate image coordinates, not OHLC.
EXTREMA=[(306,777),(336,648),(573,821),(528,940),(377,589),(100,380),
         (125,629),(633,929),(421,750),(201,735),(483,945),(795,1093)]
RECT=(380,440)
TOL=15
ENTRYPOINTS=("fede_2026_model_review_contract","fede_2026_bound_context_review",
 "fede_2026_ledger_contract_adapter","fede_2026_risk_position_review","fede_2026_frozen_synthetic_cohort",
 "fede_b2026_execution_spec","strategy_fidelity_gate")
HISTORICAL=("fede_bpr_geometry_review","fede_vpr_bpr_terminology_review","fede_vpr_bpr_caption_inventory",
 "fede_vpr_cross_source","fede_vpr_pixel_geometry")

def scan(extrema,rect,tol):
    if type(tol) is not int or tol<0 or len(extrema)!=12 or rect[0]>=rect[1] or any(h>=l for h,l in extrema):
        raise ValueError("Invalid bounded image inventory")
    origin=datetime(2023,12,14,9,30)
    def label(i):return (origin+timedelta(minutes=3*i)).strftime("%H:%M")
    gaps=[]
    for i in range(2,len(extrema)):
        ah,al=extrema[i-2];ch,cl=extrema[i]
        for direction,top,bottom in (("bullish",cl,ah),("bearish",al,ch)):
            if bottom-top+2*tol<=0:continue
            gaps.append(dict(formation_bar=label(i),available_if_completed=label(i+1),direction=direction,
              top_y=top,bottom_y=bottom,guaranteed_positive_width=bottom-top-2*tol>0,
              possible_top_range=[top-tol,top+tol],possible_bottom_range=[bottom-tol,bottom+tol]))
    pairs=[]
    for a,b in combinations(gaps,2):
        if a["direction"]==b["direction"]:continue
        top=max(a["top_y"],b["top_y"]);bottom=min(a["bottom_y"],b["bottom_y"])
        if bottom-top+2*tol<=0:continue
        # Necessary edge-overlap condition, deliberately conservative.
        possible=abs(top-rect[0])<=2*tol and abs(bottom-rect[1])<=2*tol
        pairs.append(dict(first=a["formation_bar"],second=b["formation_bar"],top_y=top,bottom_y=bottom,
           guaranteed_positive_width=bottom-top-2*tol>0,rectangle_edge_match_possible=possible,
           available_if_completed=b["available_if_completed"]))
    return dict(visible_bars=len(extrema),gaps=gaps,opposing_pairs=pairs,
        possible_full_rectangle_matches=sum(x["rectangle_edge_match_possible"] for x in pairs),
        scope="local 12 visible candles only; last candle completion unverified; no other timeframes or prior gaps")

def dependencies():
    seen=set();todo=list(ENTRYPOINTS);edges=set();dynamic=[]
    while todo:
        name=todo.pop()
        if name in seen:continue
        path=ROOT/(name+".py")
        if not path.is_file():raise ValueError("Missing local entry module: "+name)
        seen.add(name);tree=ast.parse(path.read_text(encoding="utf-8-sig"))
        for n in ast.walk(tree):
            if isinstance(n,ast.Import):imports=[a.name for a in n.names]
            elif isinstance(n,ast.ImportFrom) and n.level==0:imports=[n.module]
            else:imports=[]
            for dep in imports:
                if dep and (ROOT/(dep+".py")).is_file():
                    edges.add((name,dep));todo.append(dep)
            if isinstance(n,ast.Call) and ((isinstance(n.func,ast.Name) and n.func.id in ("__import__","eval","exec")) or (isinstance(n.func,ast.Attribute) and n.func.attr=="import_module")):
                dynamic.append([name,n.lineno])
    fields=sorted(set(SHARED+tuple(y for v in SPECIFIC.values() for y in v)+tuple(FIELDS)))
    return {"entrypoints":list(ENTRYPOINTS),"local_modules":sorted(seen),"local_edges":[list(x) for x in sorted(edges)],
       "historical_modules_reachable":sorted(seen.intersection(HISTORICAL)),
       "named_vpr_bpr_fields":[x for x in fields if re.search(r"vpr|bpr",x,re.I)],
       "dynamic_import_or_eval_sites":sorted(dynamic),"scope":"static root-level Python imports and explicit field names only; no proof of semantic source independence"}

def build():
    d=ROOT/"data/derived/fede_full_session/context209"
    hashes={k:sha256((d/(k+".jpg")).read_bytes()).hexdigest() for k in ("ien_8","ien_12","ien_16")}
    if any(h!=FRAMES[k] for k,h in hashes.items()) or IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:raise ValueError("Unexpected source state")
    return {"frame_hashes":hashes,"crop_xywh":[950,300,220,420],"enlargement":3,
       "manual_extrema_y":EXTREMA,"rectangle_y":RECT,"tolerance_px":TOL,"geometry":scan(EXTREMA,RECT,TOL),
       "static_dependency_audit":dependencies(),"historical_source_status":"BLOCKED_SOURCE",
       "historical_vpr_equivalence":None,"source_exclusion_certified":False,
       "source_selected_pair":None,"actual_ohlc_recovered":False,
       "source_assertions_added":0,"execution_authorized":False,"backtest_trades":0}
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
