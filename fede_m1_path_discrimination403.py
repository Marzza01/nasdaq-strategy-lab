"""Cross-case falsification of unique-FVG path interpretations; no policy selection."""
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_asia_pm_candidates import ROOT,DATA,load,contiguous,MIN
from fede_2026_source_schedule import NY
from fede_2026_ifvg import detect_fvgs
from fede_2026_bound_context_review import digest
from fede_m1_visual_zone_match402 import PUBLIC as PARENT
from fede_ifvg_version_scope import cues,window

PUBLIC=ROOT/"reports/fede_m1_path_discrimination_section403_2026-12-12.json"
PARENT_SHA="33ce2ee5fec2759c3aeef68ccf5d8ac6e1f519a8582971e964bde8176eb12cac"
CAPTION_SHA="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
FRAME_SHA="e82b3f9b04f18220ecd12e6dfb209c44a7f266feb3d0ff4bc01f0a7501d5a079"
# Explicit comparison anchors, not source-selected leg starts.
ANCHORS={"early_0915":15,"preopening_0929":29,"opening_0930":30}
CUTS={17:33,20:41}

def inspect(bars,day):
    origin=datetime(2026,8,day,9,15,tzinfo=NY)
    cut=datetime(2026,8,day,9,CUTS[day],tzinfo=NY)
    if len(bars)!=(cut-origin)//MIN or any(b["timestamp"]!=origin+i*MIN for i,b in enumerate(bars)):
        raise ValueError("Exact completed comparison prefix required")
    last=len(bars)-1;gaps=[]
    for g in detect_fvgs(bars,1):
        if g.direction!=1:continue
        i=g.created_index
        wick=next((j for j in range(i+1,len(bars)) if bars[j]["low"]<g.lower),None)
        close=next((j for j in range(i+1,len(bars)) if bars[j]["close"]<g.lower),None)
        def at(j):return (origin+j*MIN).isoformat() if j is not None else None
        gaps.append(dict(triplet_start=at(i-2),formation_bar=at(i),available_at=at(i+1),
            first_wick_available_at=at(wick+1) if wick is not None else None,
            first_close_available_at=at(close+1) if close is not None else None,
            width_ticks=round((g.upper-g.lower)*4),formed_before_trigger_bar=i<last,
            wick_now=wick==last,close_now=close==last,
            wick_active_at_trigger_start=wick is None or wick>=last,
            close_active_at_trigger_start=close is None or close>=last,
            source_selected=None))
    variants={}
    for label,m in ANCHORS.items():
        anchor=datetime(2026,8,day,9,m,tzinfo=NY)
        for field in ("triplet_start","formation_bar","available_at"):
            members=[g for g in gaps if g["formed_before_trigger_bar"] and datetime.fromisoformat(g[field])>=anchor]
            for mode in ("all_formed","wick_active","close_active"):
                active=members if mode=="all_formed" else [g for g in members if g[mode+"_at_trigger_start"]]
                name="/".join((label,field,mode))
                variants[name]=dict(member_count=len(active),members=[g["formation_bar"] for g in active],
                    wick_now_count=sum(g["wick_now"] for g in active),close_now_count=sum(g["close_now"] for g in active),
                    unique_and_close_now=len(active)==1 and active[0]["close_now"],
                    source_path_selected=None)
    return dict(cut=cut.isoformat(),gaps=gaps,variants=variants,source_path_selected=None)

def build():
    prior=json.loads(PARENT.read_text(encoding="utf-8"))
    if digest(prior)!=PARENT_SHA:raise ValueError("Parent report mismatch")
    caption=ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt"
    raw=caption.read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Source track mismatch")
    track=cues(raw)
    if not all(t in window(track,1160,1191) for t in ("nico fair value gap","en el camino","invalidando","apenas cierra")):raise ValueError("Source anchor missing")
    frame=ROOT/"reports/_source_video_temp/section388/frame_1186.jpg"
    if sha256(frame.read_bytes()).hexdigest()!=FRAME_SHA:raise ValueError("Frame identity mismatch")
    results={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        h=sha256(path.read_bytes()).hexdigest()
        if h!=prior["cases"]["aug20_ifvg"]["feeds"][sym]["input_sha256"]:raise ValueError("Archive mismatch")
        data=load(path);r={}
        for day,m in CUTS.items():
            start=datetime(2026,8,day,9,15,tzinfo=NY);cut=datetime(2026,8,day,9,m,tzinfo=NY)
            bars=contiguous(data,start,(cut-start)//MIN)
            if bars is None:raise ValueError("Missing comparison prefix")
            r[str(day)]=inspect(bars,day)
        results[sym]=r
    keys=list(results["NQ"]["17"]["variants"])
    consistent=[k for k in keys if all(results[s][str(d)]["variants"][k]["unique_and_close_now"] for s in results for d in CUTS)]
    selected={s:{d:{k:v["variants"][k]["members"] for k in consistent} for d,v in r.items()} for s,r in results.items()}
    return dict(section=403,parent_sha256=PARENT_SHA,source_video_id="IzV6U0RjU7k",
        caption_sha256=CAPTION_SHA,frame_sha256=FRAME_SHA,source_passage_seconds=[1160,1191],
        variants_per_case=len(keys),consistent_comparators=consistent,consistent_member_identities=selected,
        results=results,scope="two retrospective examples, two correlated feeds, not independent holdout",
        frame_observation="Zoomed chart at 1186 has cursor 09:29 and short drawing; no separately outlined 1m FVG or selected path start.",
        source_path_anchor=None,source_gap_selected=None,source_minimum_width=None,
        source_rule_certified=False,execution_authorized=False,official_results_changed=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("CONSISTENT",len(r["consistent_comparators"]),r["consistent_comparators"])
    print("MEMBERS",r["consistent_member_identities"])
    print("SHA",digest(r))
