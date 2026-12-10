"""Primary historical clip identity and scoped visual observations; no source rule promotion."""
import json
from pathlib import Path
from hashlib import sha256
from fede_vpr_bpr_caption_inventory import build_inventory
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_historical_visual_scope_section207_2026-12-10.json"
CLIPS={
"rg6Pk9doyAU":("ac35c223ba9d9c43da16f9f086a62808aaab5707bb5a06ce199aec29114b79d0",4016996,[1230,1295]),
"8S2r0eqPt4g":("44f112bb6f8e77ee5afdcb4d071bd0814f621416dd229d9936cdd47acafddb92",10012025,[640,692])}
FRAMES={
"context_20":"a92d110c167365f740b9e16fde0073948d455a4476009efafec80c6e810c0d36",
"context_25":"7d9270f905b58466fa487e012120df77887242e302c50e05d0feaf419912f5b1",
"context_30":"2a81f312b1634802eb022c2ac74f80c43cedd3c20fb7456234d6073e25b29fa6",
"context_38":"60df4d191ba130927e355afac7cc462d7c67fbe3625d816f8ceeb5c1e10b344c",
"context_43":"a797419c912a3192f221a0139b2a329d6c73ef4244ad47c97048ad3ee02383cf",
"context_49":"70e77ed72c6c6a9b28dc1415389a80b2e5aafd5fd344e5ac944a9693322bb9e8",
"context_55":"3fc8926419d1af2d4bb9ed45b1077174927f0661024a58ded36f31408b85d6b3",
"bpr_9":"f100469c711457cb58a5f16cabace3ba44cffc6dc379da5a3f4ad0eee64c1180",
"bpr_13":"9584001cde0ed650508814ea9c10fc9b329a95c4d0bce02b7ff8c957537803a8",
"bpr_20":"b7586ee8d0b25b4cbbc987bf9c40f6d6034f11d26cc0aac541d93e2f3acc7a06",
"bpr_38":"b14322cdf53762026dc574bf14dbc61e7667c4ca96c589ce6d0976a7bbba2f01",
"bpr_43":"03d5898e7ced734395e4ba3f1bef6d516a245252124f9bee1b7c7deb8e504476",
"bpr_47":"606452a51c8e209050d042b2c7aae87dc992d7b5d0b4881a460c0ace59019969"}
CAPS={"rg6Pk9doyAU":"4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed",
"8S2r0eqPt4g":"f3372dc6eeab011696a4ddbb53e3b55033bc22867dc7e5a344c6457f8b906aaf"}

def hashfile(p):return sha256(p.read_bytes()).hexdigest()
def summarize(clips,frames,caps,inventory):
    if clips!=CLIPS or frames!=FRAMES or caps!=CAPS:raise ValueError("Primary evidence identity mismatch")
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 or inventory["semantic_equivalence_confirmed"] or inventory["detector_authorized"]:
        raise ValueError("Unexpected promotion")
    row=next(t for t in inventory["tracks"] if t["video_id"]=="8S2r0eqPt4g")
    if row["sha256"]!=CAPS["8S2r0eqPt4g"] or [g["label"] for g in row["groups"]]!=["BPR","VPR"]:
        raise ValueError("Caption grouping changed")
    return {"clips":{k:{"sha256":v[0],"bytes":v[1],"requested_source_seconds":v[2]} for k,v in clips.items()},
       "frame_hashes":frames,"caption_hashes":caps,"clip_offsets_are_not_exact_source_timestamps":True,
       "ifvg_context":{"instrument":"SPX500USD","feed_label":"OANDA","chart_date":"2023-12-12","visible_timeframe_minutes":5,
           "prior_report_3m_label_not_visual_timeframe":True,
           "observations":[{"clip_seconds":[20,25,30],"state":"bullish body and wick remain below upper rectangle edge"},
           {"clip_seconds":[38,43,49],"state":"preceding thin candle wick beyond upper edge and body inside; following blue body above upper edge; drawn MSS line remains higher"},
           {"clip_seconds":[55],"state":"long drawing visible after body above rectangle; marked MSS line not reached by displayed candles"}],
           "wick_only_entry_confirmed":False,"general_exception_confirmed":False,"mss_reference_distinct":True},
       "vpr_bpr_context":{"instrument":"XAUUSD","feed_label":"OANDA","chart_date":"2023-12-28",
           "observations":[{"clip_seconds":[9],"timeframe_minutes":60,"state":"upper rectangle selected, labels approx 2081.016 and 2084.050"},
           {"clip_seconds":[13],"timeframe_minutes":30,"state":"same upper price band retained"},
           {"clip_seconds":[20,38,43,47],"timeframe_minutes":15,"state":"upper band retained; later high below band and 09:30 opening reference"}],
           "caption_groups":row["groups"],"same_zone_context_supported":True,
           "two_opposing_fvg_triplets_certified":False,"exact_spoken_acronym_verified":False,
           "semantic_equivalence_confirmed":False,"detector_authorized":False},
       "source_assertions_added":0,"definitive_2026_rule_confirmed":False,"execution_authorized":False,"backtest_trades":0}

def build():
    clips={}
    for k,v in CLIPS.items():
        p=ROOT/f"reports/_source_video_temp/{k}_context207.mp4"
        clips[k]=(hashfile(p),p.stat().st_size,v[2])
    frames={k:hashfile(ROOT/f"data/derived/fede_full_session/context207/{k}.jpg") for k in FRAMES}
    caps={"rg6Pk9doyAU":hashfile(ROOT/"reports/_source_caption_temp/rg6Pk9doyAU.es-orig.vtt"),
          "8S2r0eqPt4g":hashfile(next((ROOT/"Fede/Source_Library/IFVG_Playlist_2024").glob("8S2r0eqPt4g*.vtt")))}
    return summarize(clips,frames,caps,build_inventory())

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
