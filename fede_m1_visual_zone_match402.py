"""Reopened primary drawings matched to bounded archive geometry; not authenticated labels."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,aggregate,MIN
from fede_2026_source_schedule import NY
from fede_2026_source_example_path_crosscheck import fit
from fede_2026_ifvg import detect_fvgs
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_visual_zone_match_section402_2026-12-12.json"
CASES={
 "aug20_ifvg":dict(day=20,start_day=20,start_hour=7,start_minute=30,cut_minute=41,tf=1,side=1,
    frame="section390/example_993.jpg",frame_sha256="be880386c93338c39cfd4323bf87d808a7f8984a6a1f125288aa0193acdaecc4",
    display=[1600,900],close_y={30:543,31:339,32:363,34:397,35:283,37:296,38:313,40:400},
    zone_y=[311,363],drawing_left="09:33",drawing_right="10:02",zone_label="IFVG"),
 "aug17_poi":dict(day=17,start_day=16,start_hour=18,start_minute=0,cut_minute=33,tf=30,side=-1,
    frame="section388/frame_1184.jpg",frame_sha256="96cc933fa6ce8cda9f35bfc981f1895857ccc25106de5a39264f57a6bb07ef19",
    display=[2104,1184],close_y={25:642,26:623,27:669,28:680,29:697,30:490,31:518,32:777},
    zone_y=[290,513],drawing_left=None,drawing_right=None,zone_label="upper_context_rectangle")
}

def match(bars,c):
    start=datetime(2026,8,c["start_day"],c["start_hour"],c["start_minute"],tzinfo=NY)
    cut=datetime(2026,8,c["day"],9,c["cut_minute"],tzinfo=NY)
    if len(bars)!=(cut-start)//MIN or any(b["timestamp"]!=start+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact completed prefix required")
    lookup={b["timestamp"].astimezone(NY):b for b in bars}
    prices=[lookup[datetime(2026,8,c["day"],9,k,tzinfo=NY)]["close"] for k in c["close_y"]]
    metrics,slope,intercept=fit(prices,list(c["close_y"].values()))
    if slope>=0:raise ValueError("Invalid screen scale")
    tf=c["tf"];n=len(bars)//tf*tf
    out=[]
    def clock(i):return (start+i*MIN).isoformat()
    for g in detect_fvgs(aggregate(bars[:n],tf),tf):
        if g.direction!=c["side"]:continue
        top=slope*g.upper+intercept;bottom=slope*g.lower+intercept
        errs=[abs(top-c["zone_y"][0]),abs(bottom-c["zone_y"][1])]
        av=(g.created_index+1)*tf
        wick=next((i for i in range(av,len(bars)) if (bars[i]["low"]<g.lower if g.direction==1 else bars[i]["high"]>g.upper)),None)
        close=next((i for i in range(av,len(bars)) if (bars[i]["close"]<g.lower if g.direction==1 else bars[i]["close"]>g.upper)),None)
        contact=next((i for i in range(av,len(bars)) if bars[i]["low"]<=g.upper and bars[i]["high"]>=g.lower),None)
        out.append(dict(triplet_start=clock((g.created_index-2)*tf),formation_bar=clock(g.created_index*tf),available_at=clock(av),
            predicted_zone_y=[round(top,2),round(bottom,2)],max_edge_error_px=round(max(errs),2),
            mean_edge_error_px=round(sum(errs)/2,2),first_wick_available_at=clock(wick+1) if wick is not None else None,
            first_strict_close_available_at=clock(close+1) if close is not None else None,
            first_contact_available_at=clock(contact+1) if contact is not None else None,source_selected=None))
    out.sort(key=lambda x:(x["max_edge_error_px"],x["mean_edge_error_px"],x["formation_bar"]))
    return dict(fit=metrics,candidate_count=len(out),top_matches=out[:3],
        within_3px=sum(x["max_edge_error_px"]<=3 for x in out),within_6px=sum(x["max_edge_error_px"]<=6 for x in out),
        within_12px=sum(x["max_edge_error_px"]<=12 for x in out),
        tolerance_is_engineering_not_source=True,raw_prices_published=False,source_identity_certified=False)

def build():
    results={}
    for name,c in CASES.items():
        frame=ROOT/"reports/_source_video_temp"/c["frame"]
        if sha256(frame.read_bytes()).hexdigest()!=c["frame_sha256"]:raise ValueError("Original frame hash mismatch")
        start=datetime(2026,8,c["start_day"],c["start_hour"],c["start_minute"],tzinfo=NY)
        cut=datetime(2026,8,c["day"],9,c["cut_minute"],tzinfo=NY)
        feeds={}
        for sym in ("NQ","MNQ","ES"):
            path=DATA.with_name(sym+"_1m_sample.csv")
            bars=contiguous(load(path),start,(cut-start)//MIN)
            if bars is None:raise ValueError("Missing archive prefix")
            feeds[sym]=dict(input_sha256=sha256(path.read_bytes()).hexdigest(),**match(bars,c))
        results[name]=dict(case=c,feeds=feeds)
    return dict(section=402,source_video_id="IzV6U0RjU7k",cases=results,
        fresh_visual_review=True,manual_pixel_approximation=True,source_feed_authenticated=False,
        source_gap_identity_certified=False,source_poi_identity_certified=False,source_entry_time_certified=False,
        execution_authorized=False,official_results_changed=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2,ensure_ascii=True)+chr(10),encoding="utf-8")
    for k,v in r["cases"].items():
        for sym,z in v["feeds"].items():print(k,sym,z["fit"],z["candidate_count"],z["within_3px"],z["within_6px"],z["top_matches"][:1])
    print("SHA",digest(r))
