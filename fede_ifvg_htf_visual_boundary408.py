"""Historical HTF wick crossing: visual source context, not a 2026 trigger rule."""
import json
from hashlib import sha256
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

PUBLIC=ROOT/"reports/fede_ifvg_htf_visual_boundary_section408_2026-12-12.json"
PARENT=ROOT/"reports/fede_ifvg_context_review_section389_2026-12-12.json"
PARENT_SHA="d57faebeecedcaa5a86f3516cc980c954839a85064379f9695c9790eba9bfbe7"
CLIP_SHA="dc71e4317c787359c5b75b526de76dde5475a8056b520e5ef14936e558b318a2"
CAPTION_SHA="f3372dc6eeab011696a4ddbb53e3b55033bc22867dc7e5a344c6457f8b906aaf"
FRAMES={
5:"471f5b5009b621a1085fe65efbbef8be5f82a576d75d8b1c6f7700503036e9d6",
10:"276f99b86597af811849fec6e63b8c839ab97b3d3c6cf9dcea1d40f3e30232ea",
13:"890855e87e9e0f8d7e82a4ae983e096595bd071532c67fb83c776b92a5c5efd4",
16:"70d0a27da1b24c4886f903e7c6172a5f4c834489f1f24ae50aa830e6bd9969b6",
20:"98ddfad55f8bfa2c3e7ae3d0adf36394ec782e2bf199d804bc23bcce394d3297",
23:"9fb8e535f481fda83e40afbf0322f6815a67e714e6c51c6ff108229a9a15db00",
26:"e6801d95d3e747e13815dc0b25b3b3cb3dc0262f7a3cb8df13c3c838ecf6a2d9",
30:"6b05e623ed1ffef5c8e28f897427baa04eb5b7ad56e02c6cb53663fba9930c7b",
35:"ed8f6a50cadc56829645f7b368beead014cc73d3c6b8e5ac3684c851478717b7"}

def visual_relation(*,edge_y,wick_y,body_bottom_y,uncertainty_px):
    """Downward crossing in screen coordinates; uncertainty is a manual allowance."""
    if type(uncertainty_px) is not int or uncertainty_px<0 or body_bottom_y>wick_y:
        raise ValueError("Invalid visual geometry")
    # Require disjoint intervals even if both measurements vary independently.
    return dict(wick_beyond=wick_y-edge_y>2*uncertainty_px,
                body_inside=edge_y-body_bottom_y>2*uncertainty_px,
                source_entry_trigger=None)

def build():
    prior=json.loads(PARENT.read_text(encoding="utf-8"))
    if digest(prior)!=PARENT_SHA or prior["historical_wick_exception_confirmed"] or IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:
        raise ValueError("Historical boundary changed")
    d=ROOT/"reports/_source_video_temp"
    if sha256((d/"8S2r0eqPt4g_context408.mp4").read_bytes()).hexdigest()!=CLIP_SHA:raise ValueError("Clip identity")
    raw=(ROOT/"reports/_source_caption_temp/8S2r0eqPt4g.es-orig.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Caption identity")
    c=cues(raw)
    for a,b,terms in [(620,630,("4 horas o en una hora","structor shift")),(633,640,("lo invalido","mecha la atraves")),(641,654,("tambien","imbalance","bpr"))]:
        # Rolling captions preserve accent variants; do not normalize the stored track.
        from unicodedata import normalize,combining
        txt="".join(ch for ch in normalize("NFD",window(c,a,b)) if not combining(ch))
        if not all(t in txt for t in terms):raise ValueError("Caption anchor absent")
    for t,h in FRAMES.items():
        if sha256((d/"section408"/f"frame_{t}.jpg").read_bytes()).hexdigest()!=h:raise ValueError("Frame identity")
    reading=dict(edge_y=450,wick_y=458,body_bottom_y=398,uncertainty_px=2)
    result=visual_relation(**reading)
    if not result["wick_beyond"] or not result["body_inside"]:raise ValueError("Visual comparison unresolved")
    return dict(section=408,source_video_id="8S2r0eqPt4g",historical_scope="2024 playlist example; XAUUSD OANDA chart December 2023",
        parent_sha256=PARENT_SHA,caption_sha256=CAPTION_SHA,clip_sha256=CLIP_SHA,
        requested_video_seconds=[615,656],clip_offsets_are_exact_source_timestamps=False,
        frame_sha256={str(k):v for k,v in FRAMES.items()},
        extraction="ffmpeg -ss CLIP_OFFSET -i CLIP -frames:v 1 -q:v 2",
        caption_spans=[[620,630],[633,640],[641,654]],
        observations=[
            dict(offsets=[5,10,13,16],observation="4H then 1H chart, HIGH and separate MSS level drawn."),
            dict(offsets=[20,23],observation="Lower contextual rectangle selected, then removed; cursor points toward crossing lower wick. Visible bodies of crossing candle remain above the lower rectangle edge."),
            dict(offsets=[26,30,35],observation="Separate upper rectangle drawn and edited below HIGH; no entry position drawing or exact opposing triplets shown.")],
        lower_rectangle_frame20=dict(visible_timeframe_minutes=60,manual_screen_pixels=reading,
             pixel_comparison=result,approximate_only=True,ohlc_feed_authenticated=False),
        conclusion=dict(historical_htf_wick_crossing_visually_supported=True,
            contextual_wick_invalidation_caption_supported=True,
            exact_source_gap_triplet=None,source_completed_candle_status=None,
            independent_audio_review=False,source_entry_accepted_by_wick=None,
            historical_general_body_close_retained=True,
            historical_universal_wick_exception_confirmed=False,bpr_vpr_equivalence_confirmed=False,
            definitive_2026_ifvg_rule_confirmed=False),
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False,official_results_changed=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8");print("SHA",digest(r))
