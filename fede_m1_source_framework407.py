"""Primary 2026 M1 framework, separated from implementation and case evidence."""
import json
from hashlib import sha256
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_2026_model_review_contract import SHARED,SPECIFIC

PUBLIC=ROOT/"reports/fede_m1_source_framework_section407_2026-12-12.json"
VIDEO_SHA="b3abc7416f27123e24a1b1023e8521d10fc3d032e4105badee6d306dd6880465"
REPORT_SHA="c0638001d8cf7ed2dad52a1af83c8ed559e915c12eef931a0506de54aa5cd122"
CAPTION_SHA="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
FRAME_SHA={
580:"7b91b3cdc7140adf3b9216374b7237cebb02374a3cfc9862d0b59db5b1e5eeec",
600:"8c6b33d406db1241d69a0e859e3d1f41dbb72ab79ed1cd2d9dd370060ce953a5",
613:"f5c721b3628d6cf99abff956b4a417581104c47fb43bbbfc7d0e524dca2648a8",
626:"526056e24a8a6543fdcf986a0bacb71aeb0062bec749fe4f16da18e47b56c457",
637:"5f6a6dcdfdbe884ef8091df417ce42cb67b5193f78c7510679203909210f0180",
644:"f98d078e05a34cfbdd86e5cd24b77dc4080d021d0c650dec0e1d401dd2444404",
880:"3d85588f91f5d40e86502e62e05fa4d9758a891352fd5b1ccb764eed2800d104",
893:"0cdf9ce6946319e233f63e6acadc30e98b622e8a007fab00a3448c23eb0afba0",
991:"11cb1fc585f96b1d5f9f4537b3af87574cf1642ee9c9ef7b023fa9d58be54a09"}
# Concept-level source support does not assign a condition state at a market cutoff.
FIELDS={
"liquidity_selection":("explicit_core_concept",[594,613],"Liquidity take/manipulation; reference selection, threshold and native timeframe open."),
"ifvg_invalidation":("explicit_core_concept",[594,613],"IFVG required; exact selected gap and acceptance threshold open."),
"target_selection":("explicit_core_concept",[594,613],"Clear objective required; ranking, offset and intermediate selection open."),
"opening_manipulation":("explicit_m1_sequence",[620,647],"Opening manipulation described; exact opening reference and chronology open."),
"poi_reaction":("explicit_m1_sequence",[623,631],"Reaction to an area/FVG described; exact zone, eligibility and reaction threshold open."),
"path_clarity":("worked_example_context",[1160,1191],"One FVG on illustrated path; no universal start/end or active-zone count specified."),
"htf_context_reviewed":("context_preference",[1145,1180],"Trend-aligned ideal described; no hierarchy or mandatory alignment gate specified.")}

def build():
    d=ROOT/"reports/_source_video_temp";p=d/"definitive_2026_strategy.f137.mp4"
    if sha256(p.read_bytes()).hexdigest()!=VIDEO_SHA:raise ValueError("Video identity mismatch")
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Caption identity mismatch")
    c=cues(raw)
    checks=[(594,613,("tres simples","toma de liquidez","ifvg","objetivo claro")),
       (620,631,("manipulaci","reaccione a un punto de","fair value gap")),
       (632,640,("probablemente","9:30","10:00")),
       (641,650,("variable 2","apertura manipule")),
       (1145,1180,("lo ideal","a favor de la tendencia")),
       (1160,1191,("nico fair value gap","en el camino","apenas cierra")),
       (975,1000,("variable uno","apertura","manipula un"))]
    for a,b,terms in checks:
        if not all(t in window(c,a,b) for t in terms):raise ValueError("Caption anchor missing")
    for t,h in FRAME_SHA.items():
        if sha256((d/"section407"/f"frame_{t}.jpg").read_bytes()).hexdigest()!=h:raise ValueError("Frame identity mismatch")
    if set(FIELDS)!=set(SHARED+SPECIFIC["M1"]):raise ValueError("Condition inventory mismatch")
    return dict(section=407,source_video_id="IzV6U0RjU7k",source_video_sha256=VIDEO_SHA,source_caption_sha256=CAPTION_SHA,
        source_caption_spans=[list(x[:2]) for x in checks],
        frame_sha256={str(k):v for k,v in FRAME_SHA.items()},
        extraction="1080p original video, ffmpeg -ss SECOND -i VIDEO -frames:v 1 -q:v 2",
        frame_observations=[
            dict(seconds=[580,600,613,626,637,644],scope="schematic",observation="Three model line drawings; M1 has opening marker, downside excursion into a shaded area, and recovery. At 637 the low-area rectangle and selected long-position tool are visible. No actual candle triplet, executable stop buffer or market-time decision in schematic."),
            dict(seconds=[880,893],scope="M3 explanation, not M1",observation="5m context rectangle then 30s chart with small selected rectangle; not evidence of M1 trigger cadence."),
            dict(seconds=[991],scope="M1 worked example",observation="1m chart, opening marker and short-position illustration, distinct from schematic.")],
        condition_roles={k:dict(role=v[0],caption_seconds=v[1],boundary=v[2],case_state_inferred=None) for k,v in FIELDS.items()},
        core_concepts=["liquidity_selection","ifvg_invalidation","target_selection"],
        m1_context_sequence=["opening_manipulation","poi_reaction"],
        timing=dict(ny_am_typical_start="09:30",ny_am_typical_end="10:00",source_qualifier="probable",fixed_30minute_veto_confirmed=False),
        fallback=dict(m2_if_m1_not_present_narrated=True,exact_absence_adjudication=None),
        scope="direct original automatic captions and fresh visual inspection; not independent audio verification",
        historical_context_exception_not_reopened=True,source_model_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)

def load_verified():
    r=json.loads(PUBLIC.read_text(encoding="utf-8"))
    if digest(r)!=REPORT_SHA:raise ValueError("Source framework report digest mismatch")
    return r

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("SHA",digest(r))
