"""Versioned caption and visual evidence for historical IFVG exception candidates."""
from pathlib import Path
from hashlib import sha256
import json
from fede_ifvg_version_scope import cues,window,build as prior_scope
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_ifvg_cross_source_exception_section251_2026-12-10.json"
MANIFEST=ROOT/"reports/fede_ifvg_playlist_caption_manifest_2026-12-04.json"
LIB=ROOT/"Fede/Source_Library/IFVG_Playlist_2024"
CLIP=ROOT/"reports/_source_video_temp/8S2r0eqPt4g_context251.mp4"
FRAMES=ROOT/"data/derived/fede_full_session/context251"
CHECKS=(
 ("Fn3ag4ZCtv8",192,240,("mientras que la mecha","se está respetando"),"wick_not_sufficient_in_explained_case"),
 ("b3J2WrpJVa8",490,520,("no hay un cuerpo","desplazamiento al alza"),"body_displacement_vs_wick"),
 ("cVXPMoafJmo",380,412,("único fair value gap","cuerpo de vela","encima de ese vacío"),"single_path_gap_and_body_close"),
 ("cVXPMoafJmo",575,605,("2 minutos","único fair value gap","cuerpo de vela"),"two_minute_example_body_close"),
 ("1lyqcNHUeo8",832,864,("cuerpo de vela que cierre","encima de esta"),"body_close_definition"),
 ("8S2r0eqPt4g",445,483,("buscando una reentrada","mecha invalido","todas las confluencias"),"wick_invalidation_reentry_language"),
 ("8S2r0eqPt4g",620,654,("esta mecha la atravesó","bpr"),"higher_timeframe_wick_and_bpr_language"),
)
FRAME_HASHES={
 8:"064d02e446afaa5851aedd4c9e6d1b19adda7d3dac580e1358f9a80fb187c590",
 13:"64b07e3ae04240a2cf21e327688bf4abe845e395d9e8f0aa00eb94f197ef25bc",
 16:"dc5561c4ff1880a87887ee8dd540f1c27a7b4247f490f0d334c54e39b7758e26",
 19:"c0a93ad1f3af75971afa244df5700a195c4e917bfd3d2cad5a38f4f84bb8c03f",
 23:"85ecf724699f94a0edabb8c6bdb13af4e10c771feb735a0eaf246be48ea50f72",
 28:"aeef08d273cc091706da0dd6230333f4393eb7f01c5bc3bbff64c79ffae91821"}
CLIP_SHA="3337663fc95cd58d9b1802daed64400df1315c6d34b4aacfea5f65c19dbb64e3"
def hashfile(p):return sha256(p.read_bytes()).hexdigest()
def build():
    inventory=json.loads(MANIFEST.read_text(encoding="utf-8-sig"))
    videos={v["video_id"]:v for v in inventory["videos"]}
    if len(videos)!=27 or len(list(LIB.glob("*.vtt")))!=27:raise ValueError("Playlist scope changed")
    tracks={}
    for vid,v in videos.items():
        p=LIB/f'{vid}.{v["caption_track"]}.vtt'
        if hashfile(p)!=v["sha256"]:raise ValueError("Caption hash mismatch")
        tracks[vid]=cues(p.read_bytes())
    evidence=[]
    for vid,a,b,terms,meaning in CHECKS:
        if not all(t in window(tracks[vid],a,b) for t in terms):raise ValueError("Context terms absent")
        evidence.append(dict(video_id=vid,title=videos[vid]["title"],seconds=[a,b],caption_sha256=videos[vid]["sha256"],meaning=meaning))
    if hashfile(CLIP)!=CLIP_SHA or any(hashfile(FRAMES/f"wick_{t}.jpg")!=h for t,h in FRAME_HASHES.items()):raise ValueError("Visual evidence mismatch")
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:raise ValueError("Unexpected source promotion")
    return dict(playlist_manifest_sha256=hashfile(MANIFEST),tracks_hash_checked=27,selected_caption_passages=evidence,
      caption_scope="automatic Spanish original captions; contextual reading, not independent audio verification",
      visual_case=dict(video_id="8S2r0eqPt4g",requested_video_seconds=[446,478],clip_sha256=CLIP_SHA,
        relative_frame_hashes={str(t):h for t,h in FRAME_HASHES.items()},exact_source_frame_time_authenticated=False,
        chart_symbol="SPX500USD",provider="OANDA",timeframe_minutes=3,chart_date="2024-01-10",
        visible_opening_marker="09:30",chart_zone_identity=None,
        observations=[
          "relative 8 and 13: discount/equilibrium overlay, no position drawing",
          "relative 16: long drawing anchored at chart label 10:12, entry 4767.8, stop 4763.0, target 4770.6",
          "relative 19: entry adjusted to 4766.8, stop 4759.8, target 4770.6; left anchor moved",
          "relative 23 and 28: chart zoom/pan, drawing retained with target beyond visible upper chart",
          "rightmost bullish candle has a visible upper wick extending above its body; plausible bearish gap from preceding downward displacement; exact source-selected gap not outlined"],
        completed_candle_state_authenticated=False,source_selected_gap=None,first_accepted_trigger=None,
        actual_execution=None,independent_audio_review=False),
      historical_conclusion="body close is explicitly taught in multiple sources; wick language exists in reentry and higher timeframe context, not certified as a general exception",
      definitive_2026_conclusion="no transfer of historical comparator; threshold remains unresolved",
      historical_wick_exception_confirmed=False,universal_2026_rule_confirmed=False,source_assertions_added=0,
      execution_authorized=False,backtest_trades=0)
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),ensure_ascii=False,indent=2)+chr(10),encoding="utf-8")
