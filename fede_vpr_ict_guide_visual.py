"""Guide VPR visual comparison, strictly historical retrospective evidence."""
from pathlib import Path
from hashlib import sha256
import json
from fede_ifvg_version_scope import cues,window
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_vpr_ict_guide_visual_section208_2026-12-10.json"
CAP="cc323af1ccc1dfa728551efd53ceda9c26b38bdb61ec2761cc0617ef48c64109"
CLIP="87f369533128e9f9212c5abb42230b783bec4140995228e44ca2379641e4356d"
FRAMES={
10:"ed73dafbc15558fdb15271956c2c1521737a7048c3df33c34770bf9d54bc4fa5",
20:"9962676698896db9364d1a0baa75cf017e80912b31ff98e2918d323d504a3e7d",
30:"772b13f24c7ccbc78b7039389bfe3f3b34f9c7a706431578ee3fb4bba7cd4a05",
40:"b95dedb06c12bd30d4a822ea37f912ee02112e83586bf0ab0a64ff8aeff94c9a",
50:"33e1f3db0bd987141b89fb252febf6e5c0c7a63dd7ab02201528522d3672b9ee",
60:"1dd4086bada325a9fe1a5dfb8e2d366fb595576e7db29ac432b2eebfb4652aa1",
66:"bd82da6e27496e8428d0c80a4946510f0bc5c878700a6b67c1487417a63374bf"}
PARENT=ROOT/"reports/fede_historical_visual_scope_section207_2026-12-10.json"
def hashfile(p):return sha256(p.read_bytes()).hexdigest()
def summarize(caption,clip,frames,parent):
    if sha256(caption).hexdigest()!=CAP or clip!=CLIP or frames!=FRAMES:
        raise ValueError("Primary evidence identity mismatch")
    if parent["vpr_bpr_context"]["semantic_equivalence_confirmed"] or parent["source_assertions_added"] or IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:
        raise ValueError("Unexpected promotion")
    c=cues(caption)
    for a,b,terms in ((1177,1182,("ya no estamos en mi sesi","ejemplo")),
                      (1188,1195,("15 minutos no","30 minutos","fair value gap inverso")),
                      (1203,1214,("30 minutos haya cerrado","vpr","2.64"))):
        if not all(x in window(c,a,b) for x in terms):raise ValueError("Caption context changed")
    return {"source_id":"jtJpwD6B2G4","caption_sha256":CAP,"clip_sha256":CLIP,
       "requested_source_seconds":[1150,1220],"clip_bytes":7960269,
       "frame_hashes":{str(k):v for k,v in frames.items()},"clip_offsets_not_calibrated":True,
       "illustration":{"instrument":"SPX500USD","feed_label":"OANDA","chart_date":"2023-08-04",
           "opening_marker":"09:30","timeframes_seen_minutes":[30,15,5],
           "source_explicitly_outside_own_session":True,"caption_outside_session_seconds":[1177,1182],
           "caption_ifvg_30m_seconds":[1188,1195],"caption_close_vpr_seconds":[1203,1214],
           "observations":[{"clip_seconds":10,"description":"30m rally above marked horizontal reference"},
             {"clip_seconds":20,"description":"15m view of same date"},
             {"clip_seconds":30,"description":"5m view"},
             {"clip_seconds":40,"description":"30m first bearish candle, displayed price 4529.8"},
             {"clip_seconds":50,"description":"30m next bearish candle below reference, displayed price 4520.8"},
             {"clip_seconds":60,"description":"short position drawing left label 13:00, entry 4527.4 stop 4543.1 initial target 4511.8"},
             {"clip_seconds":66,"description":"same entry and stop, target adjusted to 4485.9"}],
           "drawing_entry":"4527.4","visible_price_after_second_bearish_candle":"4520.8",
           "drawing_stop":"4543.1","drawing_targets":["4511.8","4485.9"],
           "drawing_is_not_a_fill":True,"opposing_fvg_overlap_explicitly_marked_in_reviewed_frames":False},
       "comparison":{"prior_xau_same_zone_context":parent["vpr_bpr_context"]["same_zone_context_supported"],
           "guide_links_ifvg_and_caption_vpr":True,"common_geometry_certified":False,
           "opposing_fvg_triplets_certified":False,"exact_spoken_term_verified":False,
           "semantic_equivalence_confirmed":False,"source_detector_authorized":False},
       "definitive_2026_rule_confirmed":False,"source_assertions_added":0,"execution_authorized":False,"backtest_trades":0}
def build():
    cap=next((ROOT/"Fede/Source_Library/IFVG_Playlist_2024").glob("jtJpwD6B2G4*.vtt")).read_bytes()
    clip=ROOT/"reports/_source_video_temp/jtJpwD6B2G4_context208.mp4"
    if clip.stat().st_size!=7960269:raise ValueError("Clip size mismatch")
    frames={k:hashfile(ROOT/f"data/derived/fede_full_session/context208/guide_{k}.jpg") for k in FRAMES}
    r=summarize(cap,hashfile(clip),frames,json.loads(PARENT.read_text(encoding="utf-8-sig")))
    r["parent_sha256"]=hashfile(PARENT)
    return r
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
