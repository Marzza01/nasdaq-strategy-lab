"""Causal target-distance and path-scope contrast; no source trade labels."""
import json
from datetime import datetime
from hashlib import sha256
from fede_m1_liquidity_poi_review390 import PUBLIC as PARENT,ROOT,read,hashfile,POLICY_SHA256,CAPTION
from fede_2026_bound_context_review import digest
from fede_2026_m1_m2_joint_geometry import CASES,DATA,load,contiguous,MIN
from fede_2026_model_review_contract import m1_objective_path_geometry
from fede_2026_m1_objective_ladder import build_ladder,compare_declared_final
from fede_b2026_bracket_replay import Bar
from fede_2026_source_schedule import NY
from fede_m1_offline_policy_v2 import POLICY
from fede_ifvg_version_scope import cues,window
PUBLIC=ROOT/"reports/fede_m1_target_path_source_review_section391_2026-12-12.json"
REPORTS={
"drawing":("fede_2026_target_drawing_reconciliation_2026-12-09.json","2f69962b768d095bc8a3eb95511e3fc0ad7eb93773c8a88974022a55ceb7f08c"),
"alternatives":("fede_2026_objective_alternatives_2026-12-10.json","5c5608ad25f158ca771a201f3c46227c52a16867324bd2965f67fc41900301ea"),
"crosscheck":("fede_2026_m1_poi_target_crosscheck_2026-12-08.json","d9d1b3ef8b2c078054f0e5ef06384c140126d5d13620881e5e65aaaa3285029e"),
"approach":("fede_2026_m1_path_scope_section271_2026-12-10.json","f9b610fb908de04006e2494919c0ec420d0e161ae9dcbdddf100006a3d77c890")}
ORIGINS={"session18":CASES["M1"][0],"0730":datetime(2026,8,17,7,30,tzinfo=NY)}
REFERENCE=datetime(2026,8,17,8,49,tzinfo=NY)
CUTS=tuple(datetime(2026,8,17,9,m,tzinfo=NY) for m in (31,33))
def evaluate(rows,*,symbol,scope,cut,prior):
    origin=ORIGINS[scope]
    if cut not in CUTS or not rows or len(rows)!=(cut-origin)//MIN or any(b.start!=origin+i*MIN for i,b in enumerate(rows)) or rows[-1].start+MIN!=cut:raise ValueError("Exact completed prefix required")
    g=m1_objective_path_geometry(bars=rows,cut=cut,side=-1)
    refs=[p for p in g["point_references"] if datetime.fromisoformat(p["reference_bar_start"])==REFERENCE]
    if len(refs)!=1 or not refs[0]["threshold_unobserved"]:raise ValueError("Illustrated reference missing")
    ref=refs[0]
    ladder=build_ladder(record_id=digest(dict(symbol=symbol,scope=scope,cut=cut.isoformat())),cut=cut,side=-1,local=g,htf=None)
    eligible=[l for l in ladder["levels"] if any(r["scope"]=="observer_prefix" and r["first_directional_threshold_at"] is None for r in l["references"])]
    final=next(l for l in eligible if l["distance_ticks"]==ref["distance_ticks"])
    nearest=min(eligible,key=lambda l:(l["distance_ticks"],l["level_id"]))
    compare=compare_declared_final(ladder,final["level_id"])
    if compare["nearest_local_threshold_unobserved_comparator"]!=nearest["level_id"]:raise ValueError("Nearest comparator mismatch")
    rank=eligible.index(final)+1
    if rank!=prior["roles"]["final"]["distance_rank_if_present"] or len(eligible)!=prior["distinct_unreached_ahead_pivot_prices"]:raise ValueError("Bounded inventory mismatch")
    if prior["roles"]["final"]["source_selected"] is not None:raise ValueError("Source promotion")
    return dict(symbol=symbol,scope=scope,origin=origin.isoformat(),cut=cut.isoformat(),completed_minutes=len(rows),
        illustrated_reference=REFERENCE.isoformat(),reference_available_at=ref["available_at"],pivot_widths=ref["pivot_widths"],
        candidate_distances_ticks=[l["distance_ticks"] for l in eligible],nearest_ticks=nearest["distance_ticks"],illustrated_ticks=final["distance_ticks"],
        illustrated_distance_rank=rank,nearer_unreached_levels=rank-1,illustrated_equals_nearest=final["level_id"]==nearest["level_id"],
        difference_ticks=final["distance_ticks"]-nearest["distance_ticks"],path_zone_counts=ref["path_zone_counts"],
        local_only=True,source_selected_final=None,source_selected_intermediate=None,source_path_clear=None,actual_fill=None)
def build():
    p=read(PARENT)
    if digest(p)!="4ab72ccc6153b4de172e7eb63e1dcab4b1326de3893feb8cb66eac1e33da0389" or p["policy_sha256"]!=POLICY_SHA256 or POLICY["target"]!="nearest_unreached_local_confirmed_pivot" or POLICY["path_anchor"]!="penetration_start" or POLICY["path_variant"]!="formation_bar":raise ValueError("Frozen policy changed")
    r={}
    for k,(n,h) in REPORTS.items():
        r[k]=read(ROOT/"reports"/n)
        if digest(r[k])!=h:raise ValueError("Prior report identity")
    if r["drawing"]["source_target_ranking_confirmed"] or r["alternatives"]["source_ranking_confirmed"] or not r["approach"]["source_path_not_target_path"]:raise ValueError("Source boundary")
    if hashfile(CAPTION)!=p["caption_sha256"]:raise ValueError("Caption identity")
    track=cues(CAPTION.read_bytes())
    for a,b,terms in ((1015,1070,("objetivo","fair value gap de 5 minutos","nico fair value gap en el camino")),(1070,1120,("primer m","no es mi tp","mover")),(1155,1210,("nico fair value gap en el camino","invalidando","1 a 1.3"))):
        if not all(t in window(track,a,b).lower() for t in terms):raise ValueError("Caption anchor")
    rows=[];approach=[]
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        if hashfile(path)!=r["crosscheck"]["input_hashes"][sym]:raise ValueError("Archive identity")
        data=load(path)
        for cut in CUTS:
            prior=next(x for x in r["alternatives"]["symbols"][sym]["M1"] if datetime.fromisoformat(x["cut"])==cut)
            for scope,origin in ORIGINS.items():
                b=contiguous(data,origin,int((cut-origin)/MIN))
                if b is None:raise ValueError("Missing prefix")
                rows.append(evaluate([Bar(x["timestamp"],x["open"],x["high"],x["low"],x["close"]) for x in b],symbol=sym,scope=scope,cut=cut,prior=prior))
        a=r["approach"]["symbols"][sym]
        for name,s in a["scopes"].items():
            approach.append(dict(symbol=sym,scope=name,anchor=s["anchor"],strict_close_now_by_membership={k:v["close_now"] for k,v in s["counts"].items()},source_anchor=None))
    if len(rows)!=8 or any(x["illustrated_equals_nearest"] for x in rows):raise ValueError("Unexpected contrast")
    comparisons=[]
    for sym in ("NQ","MNQ"):
        for cut in CUTS:
            a,b=[x for x in rows if x["symbol"]==sym and x["cut"]==cut.isoformat()]
            if a["candidate_distances_ticks"]!=b["candidate_distances_ticks"]:raise ValueError("Distance ladder changed by scope")
            comparisons.append(dict(symbol=sym,cut=cut.isoformat(),distance_ladder_equal=True,
                session18_intersecting_zones=sum(x["all_intersecting"] for x in a["path_zone_counts"].values()),short_prefix_intersecting_zones=sum(x["all_intersecting"] for x in b["path_zone_counts"].values()),
                session18_without_strict_beyond=sum(x["without_strict_beyond"] for x in a["path_zone_counts"].values()),short_prefix_without_strict_beyond=sum(x["without_strict_beyond"] for x in b["path_zone_counts"].values())))
    drawing=r["drawing"]["drawing_states"]["M1"]
    if [x["tool_target_relation"] for x in drawing]!=["beyond_line","beyond_line","before_line"]:raise ValueError("Drawing state changed")
    return dict(section=391,parent_sha256=digest(p),prior_reports={k:dict(name=n,sha256=h) for k,(n,h) in REPORTS.items()},source_video_id=p["source_video_id"],caption_sha256=p["caption_sha256"],
        source_caption_review_spans=[[1015,1070],[1070,1120],[1155,1210]],fresh_visual_review=False,independent_audio_review=False,
        source_role_distinction=["contextual DOL point or zone","intermediate reference","illustrated final line","position-tool target"],
        drawing_states=drawing,local_target_contrasts=rows,scope_comparisons=comparisons,approach_scope_counts=approach,
        approach_and_target_path_are_distinct=True,scope="two completed prefixes, two cutoffs, two local feeds; not full policy evaluation",source_feed_authenticated=False,
        source_target_ranking_confirmed=False,source_path_anchor_confirmed=False,source_fidelity_certified=False,policy_sha256=POLICY_SHA256,matrix_version=94,
        official_results_changed=False,execution_authorized=False,backtest_trade=False)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("REVIEW",len(r["local_target_contrasts"]),r["scope_comparisons"],"SHA",digest(r),flush=True)
