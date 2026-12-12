"""New visual observations and conservative IFVG discrimination, not source labels."""
from hashlib import sha256,file_digest
from datetime import datetime
import json
from fede_2026_bound_context_review import digest
from fede_m1_source_crosswalk387 import PUBLIC as PARENT,ROOT,VISUAL,FRAMEWORK,POLICY_SHA256
from fede_ifvg_version_scope import build as version_build,PUBLIC as VERSION,TRACKS
from fede_ifvg_cross_source_exception import build as exception_build,PUBLIC as EXCEPTION
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

PUBLIC=ROOT/"reports/fede_m1_ifvg_source_review_section388_2026-12-12.json"
PACKET=ROOT/"reports/fede_2026_ifvg_discrimination_packet_2026-12-10.json"
VIDEO=ROOT/"reports/_source_video_temp/definitive_2026_strategy.f625_2160p_vp9.mp4"
DIR=ROOT/"reports/_source_video_temp/section388"
VIDEO_SHA="b16fefc9f525226a69a704919d6a0597c549a195d334bcba02d2abe866ca02f3"
NEW={
1175:("2351f8894aab8d0f1804d17af90e582031f81edcbaa0ff5ccb4dafdf1a804bc7","30m","Rectangle with selection handles over the opening area; not an identified 1m inversion."),
1177:("049790bfa44780be89605b5996a51b08e1aa577eddd25a13d7bd4951c4ec829f","1m","Short-position overlay already present, with opening marker 09:30 and a later visible bullish candle. Cursor label 08:51 is not entry."),
1184:("96cc933fa6ce8cda9f35bfc981f1895857ccc25106de5a39264f57a6bb07ef19","1m","Selected short drawing has explicit blue left-anchor label Aug17 09:33 and right anchor 10:04; stop 25.25, target 34.25, tool closed P&L 34.25, ratio 1.36."),
1186:("e82b3f9b04f18220ecd12e6dfb209c44a7f266feb3d0ff4bc01f0a7501d5a079","1m","Zoomed view; cursor near opening candles and bottom label 09:29. No uniquely outlined inversion gap or authenticated decision clock.")}
OLD={
1173:"30m context and opening marker 09:30; no unique 1m trigger.",
1179:"1m chart and short-position overlay; cursor at 09:27 is not entry.",
1182:"Selected overlay: stop 25.25, target 48.50, ratio 1.92, open tool P&L zero; cursor label 09:32 distinct from left drawing anchor.",
1188:"Selected overlay: stop 25.25, target 34.25, ratio 1.36, closed tool P&L 34.25; chart zoom differs."}
ANCHOR="2026-08-17T09:33:00-04:00"
def read(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def hashfile(p):
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()
def compare(rows,anchor=ANCHOR):
    if len(rows)!=2 or anchor!=ANCHOR:raise ValueError("Unexpected comparison scope")
    at=datetime.fromisoformat(anchor);out=[]
    for r in rows:
        if any(r[k] is not None for k in ("source_gap_identity","source_acceptance_time","source_rejection_time","source_decision_time_assertion")):raise ValueError("Source identity promoted")
        f,w,c=[datetime.fromisoformat(r[k]) for k in ("formation_available_at","first_wick_observed_at_close","first_strict_body_close")]
        if any(x.utcoffset() is None for x in (f,w,c,at)) or not f<w<=c or (c-w).total_seconds()!=r["interval_seconds"]:raise ValueError("Chronology mismatch")
        out.append(dict(formation_bar=r["formation_bar"],wick_observed=r["first_wick_observed_at_close"],strict_close=r["first_strict_body_close"],
            discrimination_seconds=r["interval_seconds"],anchor_minus_wick_seconds=int((at-w).total_seconds()),anchor_minus_close_seconds=int((at-c).total_seconds()),
            same_observation_time=w==c,anchor_matches_wick=at==w,anchor_matches_close=at==c,
            earlier_wick_rejected_by_source=None,source_gap_selected=None,source_acceptance_time=None,source_decision_time_assertion=None))
    if [(x["anchor_minus_wick_seconds"],x["anchor_minus_close_seconds"]) for x in out]!=[(120,0),(0,0)]:raise ValueError("Local comparison changed")
    return out
def build(verify_video=True):
    prior=read(PARENT);v=read(VISUAL);packet=read(PACKET)
    if digest(prior)!="cd4a2f2d27632d979fe1b0af5c97726a4222a7329be68e0641943e10f8ae1ca5" or prior["policy_sha256"]!=POLICY_SHA256:raise ValueError("Frozen crosswalk changed")
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 or v["rule_confirmed_for_definitive_2026"] or v["exact_gap_boundaries_verified"] or v["first_eligible_candle_verified"] or packet["source_rule_confirmed"]:raise ValueError("Source promotion")
    if packet["source_id"]!=v["source_video_id"] or v["source_video_id"]!="IzV6U0RjU7k" or v["source_video_sha256"]!=VIDEO_SHA:raise ValueError("Source identity")
    if verify_video and hashfile(VIDEO)!=VIDEO_SHA:raise ValueError("Video hash mismatch")
    for fn,p,h in ((version_build,VERSION,"ab434455237dc33b51c6d56dfdf54b8aeba60cab313f2cef48a8766f7af804c0"),(exception_build,EXCEPTION,"58e3a5155f1f5ebd888df2e2dce410688beba8c0f13d0f31f528e11469043846")):
        r=read(p)
        if digest(r)!=h or fn()!=r:raise ValueError("Historical source audit mismatch")
    frames=[]
    for t,(h,tf,obs) in NEW.items():
        p=DIR/f"frame_{t}.jpg"
        if hashfile(p)!=h:raise ValueError("New visual identity")
        frames.append(dict(video_second=t,sha256=h,path=p.relative_to(ROOT).as_posix(),timeframe=tf,observation=obs,new_extraction=True))
    for t,obs in OLD.items():
        n=f"m1_exact_{t}.jpg";p=VISUAL.parent/n
        old=next(x for x in v["files"] if x["file"]==n)
        if hashfile(p)!=old["sha256"]:raise ValueError("Archived visual identity")
        frames.append(dict(video_second=t,sha256=old["sha256"],path=p.relative_to(ROOT).as_posix(),observation=obs,new_extraction=False))
    return dict(section=388,parent_sha256=digest(prior),source_video_id=v["source_video_id"],source_video_sha256=VIDEO_SHA,
        source_caption_sha256=TRACKS["IzV6U0RjU7k"][1],fresh_audio_review=False,original_auto_caption_spans=[[872,898],[1170,1190]],
        historical_reports={p.name:digest(read(p)) for p in (VERSION,EXCEPTION)},discrimination_packet_sha256=digest(packet),
        new_frame_extraction="imageio_ffmpeg ffmpeg -ss OFFSET -i SOURCE -frames:v 1 -vf scale=2560:-2 -q:v 3",
        frames=sorted(frames,key=lambda f:f["video_second"]),new_frame_count=4,reopened_frame_count=4,
        drawing_anchor_chart_time=ANCHOR,drawing_anchor_is_accepted_entry=False,chart_timezone_independently_verified=False,
        overlay_states=[dict(video_second=1182,stop_points=25.25,target_points=48.5,ratio=1.92),dict(video_second=1184,stop_points=25.25,target_points=34.25,ratio=1.36)],
        local_comparisons=compare(packet["cases"]["M1"]["comparator_rows"]),
        conclusion="09:33 drawing anchor agrees with both local strict-close times and with one local wick time. The other wick is two minutes earlier; source rejection not established. No gap identity or first eligible candle proven.",
        remaining_evidence=["exact original gap boundary and source-selected identity","source feed and chart timezone authentication","explicit first accepted or rejected trigger with prior opportunity chronology","historical wick/MSS referent and HTF/BPR exception context"],
        policy_sha256=POLICY_SHA256,matrix_version=94,source_gap_selected=None,source_rule_confirmed=False,historical_wick_exception_confirmed=False,source_fidelity_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,official_results_changed=False)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print("REVIEW",len(r["frames"]),r["local_comparisons"],"SHA",digest(r),flush=True)
