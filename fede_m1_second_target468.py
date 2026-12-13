"""Second M1 illustrated target: conditional pixel correspondence, not source selection."""
from hashlib import sha256
import json
from fede_m1_source_acceptance429 import ROOT,DATA,at,dt,bind_sources,load,contiguous,MIN,CAP
from fede_m1_visual_zone_match402 import CASES,fit
from fede_structure_liquidity_poi_tool import inventory
from fede_m1_target_hierarchy467 import PUBLIC as FIRST
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_local_journal_backup import write_new
PUBLIC=ROOT/"reports/fede_m1_second_target_section468_2026-12-13.json"
FIRST_SHA="e4b4a97b1f7549b7cbbae2ef7445dd1fc6f18d31d1bb67f58195341aebc659a4"
FILTERS=((5,2),(15,1),(15,2),(30,1))
def evaluate(bars,origin,cut):
    v=inventory(bars=bars,cut=cut)["payload"]
    cal=CASES["aug20_ifvg"]["close_y"];lookup={b["timestamp"]:b for b in bars}
    m,s,i=fit([lookup[at(20,9,k)]["close"] for k in cal],list(cal.values()))
    if s>=0:raise ValueError("Invalid scale")
    close=bars[-1]["close"];groups={}
    for r in v["liquidity"]:
        if r["side"]!=-1 or r["price"]>=close:continue
        start=(dt(r["available_at"])-origin)//MIN
        if any(b["low"]<=r["price"] for b in bars[start:]):continue
        d=round((close-r["price"])*4)
        groups.setdefault(d,set()).add((r["timeframe"],r["width"]))
    rows=[dict(distance_ticks=d,pixel_y=round(s*(close-d/4)+i,2),
        error_px=round(abs(s*(close-d/4)+i-608),2),configurations=[list(x) for x in sorted(c)])
        for d,c in sorted(groups.items())]
    matches={str(t):[x["distance_ticks"] for x in rows if x["error_px"]<=t] for t in (3,6,12)}
    nearest=min(rows,key=lambda x:x["error_px"])
    filters={}
    for tf,w in FILTERS:
        eligible=[x for x in rows if any(t>=tf and k==w for t,k in x["configurations"])]
        d=eligible[0]["distance_ticks"] if eligible else None
        filters[f"min_tf_{tf}_width_{w}"]=dict(nearest_distance_ticks=d,matches_approximate_candidate=d==nearest["distance_ticks"])
    return dict(prefix_sha256=v["prefix_sha256"],fit=m,drawn_target_y=608,drawn_entry_y=399,
        inferred_drawn_distance_ticks=round((608-(s*close+i))/(-s)*4,2),closest_pivot=nearest,
        tolerance_matches=matches,filters=filters,source_target_id=None,source_target_certified=False)
def build():
    visual,_,_=bind_sources();first=json.loads(FIRST.read_text(encoding="utf-8"))
    if digest(first)!=FIRST_SHA:raise ValueError("First comparison identity mismatch")
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAP or not all(t in window(cues(raw),975,1000) for t in ("manipula un","variable uno","objetivo")):raise ValueError("Source anchor mismatch")
    results={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(path.read_bytes()).hexdigest()!=visual["cases"]["aug20_ifvg"]["feeds"][sym]["input_sha256"]:raise ValueError("Archive mismatch")
        a=at(19,18,0);b=at(20,9,41);bars=contiguous(load(path),a,(b-a)//MIN)
        results[sym]=evaluate(bars,a,b)
    return dict(section=468,source_video_id="IzV6U0RjU7k",source_span=[975,1000],
        caption_sha256=CAP,frame=CASES["aug20_ifvg"]["frame"],frame_sha256=CASES["aug20_ifvg"]["frame_sha256"],
        fresh_visual_review=True,manual_pixel_approximation=True,first_comparison_sha256=FIRST_SHA,
        results=results,second_source_case=True,independent_performance_sample=False,
        source_target_certified=False,source_rule_confirmed=False,source_model_certified=False,execution_authorized=False)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"));print(r["results"],"SHA",digest(r),flush=True)
