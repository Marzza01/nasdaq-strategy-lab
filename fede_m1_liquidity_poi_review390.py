"""Archived primary visual/caption review of M1 liquidity and POI, no source labels."""
from collections import Counter
from fede_ifvg_context_review389 import PUBLIC as PARENT,ROOT,read,hashfile,POLICY_SHA256
from fede_m1_ifvg_source_review388 import VIDEO,VIDEO_SHA
from fede_m1_source_crosswalk387 import FRAMEWORK,bind_rules
from fede_ifvg_version_scope import cues,window
from fede_2026_bound_context_review import digest
PUBLIC=ROOT/"reports/fede_m1_liquidity_poi_review_section390_2026-12-12.json"
CAPTION=ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt"
DIR=ROOT/"reports/_source_video_temp/section390"
FRAMES={
"concept":{596:"52cc009ea3d6ede6dc4d64b2d9d0334b0d9e72e26c0188e646ea506a6e07d509",602:"fef4c5d4761f02fff423851077d0b13b212e761a69136c1292af42bc57e9363d",610:"c330283a2011788a3484bdeefc017a33d16854f2e2cfcc090c429bb5e371edac",620:"800808ac64ae41aeaf5b22257e3d9905b0e7bba05338e11536bcfbb14dabd978",628:"fa80752e1230836450d0b240dbc142009904e12734915f104ac08bfe1718edbc",637:"c7dc7520fd9239d37f41666e7da9585259062844d940257cee69dfb22c5001af"},
"example":{978:"097c45ba5308a9a2a474b40850768f285da0e7508bf5034ec937a351463a24e9",983:"245d42c6500855429b12b2850e54521e990a93800325fcee91fa2e2fb6021e26",988:"3e9804102331b59c4097f182e79f7a19c2d63c014167d789ccf61e4112ac4176",993:"be880386c93338c39cfd4323bf87d808a7f8984a6a1f125288aa0193acdaecc4",998:"5fe847238998809d8ae5ce76f99d0583d76b4053463e4f47b401ccf801d4908d",1169:"6b497221f1e351a2506c081196ffa19f5d2356bd1fcc21d430a98a6b31283be4"}}
OBS=[
dict(id="concept",kind="schematic",market_date=None,frame_seconds=[596,602,610,620,628,637],caption_seconds=[588,645],
observation="Three schematic variants; text developed at 602 and 610 names liquidity take, IFVG, clear objective. 620 shows 09:30 and conceptual opening decline/reversal. At 628/637 lower rectangle is drawn/adjusted near prior schematic lows. Not a historical candle sequence or priced trade.",
source_concept="Opening manipulation, relevant POI reaction (FVG example), IFVG and objective; early 09:30-10:00 probable, not a hard cutoff."),
dict(id="aug20_short",kind="worked_example",market_date="2026-08-20",frame_seconds=[978,983,988,993,998],caption_seconds=[975,1000],
observation="1m chart, short drawing already present. At 983/993 selected IFVG rectangle carries chart anchors 09:33 and 10:02; at 998 opening marker 09:30 visible. Price rises through earlier visible high area then declines. IFVG rectangle is a drawing, not entry time, and is distinct from the higher-context POI unless source establishes identity.",
source_concept="Narration identifies variable one, manipulation of a high at opening, IFVG for short and objective. Distinct from Aug20 M3 long example; no exact pivot, parent POI or gap triplet authenticated."),
dict(id="aug17_short",kind="worked_example",market_date="2026-08-17",frame_seconds=[1169],caption_seconds=[1155,1188],
observation="30m context chart visible at 1169; follow-on section388 frames 1175-1188 show upper zone, 1m short drawing and adjustable objective. Separate day from Aug20.",
source_concept="Narration describes bearish trend, relevant POI, two highs manipulated and unique FVG invalidation before candle-close entry. No universal two-high requirement or exact selected reference established.")]
GATES=[
("opening_liquidity","concept_supported","Opening manipulation of relevant high/low; examples one and two highs.","Which prior swing/session reference, confirmation width and sweep versus break threshold?"),
("poi_type","concept_supported","FVG explicit example of relevant POI reaction.","Exact parent timeframe, FVG identity, touch and departure; no mandatory older indicator import."),
("sequence","engineering_unresolved","Narrated linked manipulation/reaction/IFVG; sample drawings insufficient for event chronology.","Bound source reference and ordered completed events, preserving uncertain same-bar order."),
("candidate_ranking","engineering_unresolved","No ranked rule for multiple eligible pivots/POIs.","Original source adjudication of competing references, not P&L or arbitrary hash ranking."),
("target","example_only","Clear objective; short drawing and subsequent movement shown.","Exact source level, target priority and offset; do not assume nearest pivot.")]
def validate_observations(rows):
    if [r["id"] for r in rows]!=[r["id"] for r in OBS]:raise ValueError("Missing source case")
    if sorted(t for r in rows for t in r["frame_seconds"])!=sorted(t for g in FRAMES.values() for t in g):raise ValueError("Frame inventory mismatch")
    for r in rows:
        if any(r.get(k) is not None for k in ("source_liquidity_id","source_poi_id","source_entry_time","source_trade_label")):raise ValueError("Unsupported source promotion")
        if r["kind"]=="schematic" and r["market_date"] is not None:raise ValueError("Schematic treated as market case")
    return [dict(r,source_liquidity_id=None,source_poi_id=None,source_entry_time=None,source_trade_label=None) for r in rows]
def build(verify_video=True):
    prior=read(PARENT);framework=read(FRAMEWORK)
    if digest(prior)!="d57faebeecedcaa5a86f3516cc980c954839a85064379f9695c9790eba9bfbe7" or prior["policy_sha256"]!=POLICY_SHA256:raise ValueError("Prior identity")
    if framework["source"]["video_id"]!="IzV6U0RjU7k" or framework["source"]["video_sha256"]!=VIDEO_SHA:raise ValueError("Source identity")
    if verify_video and hashfile(VIDEO)!=VIDEO_SHA:raise ValueError("Video identity")
    if hashfile(CAPTION)!=framework["source"]["caption_sha256"]:raise ValueError("Caption identity")
    if framework["poi_priority"]["ranked_hierarchy"]!="not_provided":raise ValueError("Unexpected source hierarchy")
    track=cues(CAPTION.read_bytes())
    for a,b,terms in [(588,645,("toma de liquidez","objetivo claro","punto de inter","fair value gap","probablemente")),(975,1000,("manipula un","ximo","variable uno")),(1155,1188,("punto de inter","otro m","nico fair value gap","apenas cierra"))]:
        if not all(t in window(track,a,b).lower() for t in terms):raise ValueError("Caption anchor")
    refs=[]
    for name,items in FRAMES.items():
        for t,h in items.items():
            p=DIR/f"{name}_{t}.jpg"
            if hashfile(p)!=h:raise ValueError("Frame identity")
            refs.append(dict(video_second=t,sha256=h,path=p.relative_to(ROOT).as_posix()))
    groups=[dict(id=k,assessment=a,source_scope=s,acceptance_gate=g,source_rule_certified=False) for k,a,s,g in GATES]
    rules=[r for r in bind_rules() if r["id"] in ("sequence","path","tie","target")]
    if len(rules)!=4:raise ValueError("Missing V2 review groups")
    return dict(section=390,parent_sha256=digest(prior),framework_sha256=digest(framework),source_video_id="IzV6U0RjU7k",video_sha256=VIDEO_SHA,caption_sha256=hashfile(CAPTION),frame_count=len(refs),frames=refs,observations=validate_observations(OBS),distinct_market_dates=2,schematic_count=1,review_groups=groups,review_counts=dict(Counter(g["assessment"] for g in groups)),frozen_v2_review_groups=rules,extraction_recipe="ffmpeg -ss SOURCE_OFFSET -i VIDEO -frames:v 1 -vf scale=1600:-2 -q:v 3",independent_audio_review=False,chart_timezone_verified=False,source_poi_ranking_confirmed=False,source_fidelity_certified=False,policy_sha256=POLICY_SHA256,matrix_version=94,official_results_changed=False,execution_authorized=False,backtest_trade=False)
if __name__=="__main__":
    r=build();PUBLIC.write_text(__import__("json").dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("REVIEW",r["frame_count"],r["review_counts"],digest(r),flush=True)
