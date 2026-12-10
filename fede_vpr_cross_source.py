"""Cross-source visual inventory for historical VPR/BPR, not source execution."""
from pathlib import Path
from hashlib import sha256
import json
from fede_ifvg_version_scope import cues,window
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026
ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_vpr_cross_source_section209_2026-12-10.json"
SOURCES={
"rg6Pk9doyAU":("rg",[990,1025],2164744,"f2bb21d43c81e5ba37d966f7cfb1026217b119918b2fbba977e4137548705e8e","4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed",[3,8,12,16,20,25,30]),
"IENxxlTLcpU":("ien",[695,725],3102374,"6063f93fea8ed9fcf0ae552de052f284babf9f782522971287a38b33e0bd6662","b50d010797dbbc25f0256f98d0068ddfdc617adb490ff271e91d5783607249d9",[3,8,12,16,20,25]),
"KNJv6YVXxOI":("knj",[468,505],2615436,"dc1b17099a1cacc2ef3df75175caba2d3d7cf6be1226aa43e5bba5c589802cfd","ba60d17ca534967c31bb5f20ad72abb80717e436803b059b94d7d65ca58e55aa",[5,10,16,20,25,32])}
FRAMES=dict(zip(
["rg_3","rg_8","rg_12","rg_16","rg_20","rg_25","rg_30","ien_3","ien_8","ien_12","ien_16","ien_20","ien_25","knj_5","knj_10","knj_16","knj_20","knj_25","knj_32"],
"""5f3436a586421baa7b5bf96b8e4f2b96b9dc1df2efedd17e2c0f0423682c9d68
be47e4c32d47381c5352f3eecf166328c21953ccf815741649d496f7becaedac
9e01182dc07ad649cc618f5a5424f107f98272e6db42e14e1b07dab7dd305ec4
b6d51c0e6d694284e29d845efcc0223445aa2d936fcff8447b25763ae7495cb6
a7b13e9dff15dba83909c98d4428616ed3238b625d974855ce38889301cec835
8cf26fa93ec5b089689bb357009c6baebd8bdf56e683a765a53f5d30cde22b21
b63e14567c5715535a35c622518ee4a80f5c22a1dad0cdbcdee0eb82ad246ac2
2d29d554ce694bc159e8f4ab6071445a58aeb0c1a33a0f53fd87b5e8b18f76cf
ec47fdf86b9928509bb89bbb39d00d42e0af8937575de9c6735abf337c27a9ac
c7a699b170a96f572e7cf51d985048488fae8eaad88bcf2fa02d9b3e1b38056f
8878ebfda3a174359425115c5412fb8d34e83337c16aee81009c004337e32a55
83e5883c07e3d7e86f65730a98fe4ec66e34c817d6a9c0ed55b76520ca085cd9
7958cfc34af3fc9771ceb901dedd557d9aba207316d0c24b061d54394822e88c
f9a9139a80fb90604c56d8774fc1d7f1b500de696a93c2f54b65e01c018863be
d7f98bb66c40efaf4ec745d0e89d7e3b81fe39331cf82e523da9a483600425fb
584e5c82069eb7e3dc2d1757c01882435e4cbb0293ef085300571dd99b2be59c
be0c6b5ad61bb09e1aeb4545155dce0c0474235f03ea148f2444cf7c885fde9e
365d6ebe07a14a11d1b73dffdbf6f046c81944a605cd2625e87461e1cc07fdf9
3a5bc9a21681c986a4c9a7dbb203ac7641644ac51179b985f3515e81295414eb""".split()))
PARENTS=("fede_historical_visual_scope_section207_2026-12-10.json","fede_vpr_ict_guide_visual_section208_2026-12-10.json")
def hashfile(p):return sha256(p.read_bytes()).hexdigest()

def summarize(caps,clips,frames,parents):
    if set(caps)!=set(SOURCES) or frames!=FRAMES or any(sha256(caps[k]).hexdigest()!=s[4] or clips.get(k)!=(s[2],s[3]) for k,s in SOURCES.items()):raise ValueError("Evidence identity mismatch")
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 or any(p["source_assertions_added"] for p in parents) or parents[0]["vpr_bpr_context"]["semantic_equivalence_confirmed"] or parents[1]["comparison"]["semantic_equivalence_confirmed"]:raise ValueError("Unexpected source promotion")
    for k,a,b,terms in (("rg6Pk9doyAU",995,1005,("inverso","vpr")),("IENxxlTLcpU",703,714,("cierra por debajo","otro fair value","vpr")),("KNJv6YVXxOI",482,497,("vpr","inverse fair value"))):
        if not all(x in window(cues(caps[k]),a,b) for x in terms):raise ValueError("Caption context mismatch")
    rows=[
      {"video_id":"8S2r0eqPt4g","market_case":"XAUUSD/2023-12-28","review_section":207,"observed_role":"higher-timeframe zone"},
      {"video_id":"jtJpwD6B2G4","market_case":"SPX500USD/2023-08-04","review_section":208,"observed_role":"outside-session IFVG illustration"},
      {"video_id":"rg6Pk9doyAU","market_case":"SPX500USD/2023-12-14","review_section":209,"observed_role":"3m inverted zone and return-price drawing","rectangle_labels":["4738.6","4740.6"],"drawing_entry":"4738.8","displayed_price_after_inversion":"4735.2"},
      {"video_id":"IENxxlTLcpU","market_case":"SPX500USD/2023-12-14","review_section":209,"observed_role":"3m close/inversion example and later narrower rectangle","rectangle_labels":["4739.8","4740.6"],"drawing_entry":"4735.2","drawing_stop":"4744.7"},
      {"video_id":"KNJv6YVXxOI","market_case":"XAUUSD/2024-06-20","review_section":209,"observed_role":"5m context band retained on 1m and separate illustrative long","drawing_entry":"2338.090","drawing_stop":"2335.385","drawing_target":"2339.780"}]
    return {"sources":{k:{"requested_seconds":s[1],"bytes":s[2],"clip_sha256":s[3],"caption_sha256":s[4]} for k,s in SOURCES.items()},
      "frame_hashes":frames,"reviewed_video_count":len(rows),"distinct_instrument_date_cases":len({r["market_case"] for r in rows}),
      "rows":rows,"all_caption_occurrence_windows_visually_reviewed":False,
      "same_market_case_reused":True,"clip_relative_offsets_uncalibrated":True,
      "exact_spoken_term_verified":False,"opposing_triplets_certified":False,"semantic_equivalence_confirmed":False,
      "source_detector_authorized":False,"definitive_2026_required":None,"source_assertions_added":0,
      "execution_authorized":False,"backtest_trades":0}
def build():
    caps={k:next((ROOT/"Fede/Source_Library/IFVG_Playlist_2024").glob(k+"*.vtt")).read_bytes() for k in SOURCES}
    clips={}
    for k in SOURCES:
        p=ROOT/f"reports/_source_video_temp/{k}_context209.mp4";clips[k]=(p.stat().st_size,hashfile(p))
    frames={k:hashfile(ROOT/f"data/derived/fede_full_session/context209/{k}.jpg") for k in FRAMES}
    paths=[ROOT/"reports"/p for p in PARENTS]
    r=summarize(caps,clips,frames,[json.loads(p.read_text(encoding="utf-8-sig")) for p in paths])
    r["parent_hashes"]={p.name:hashfile(p) for p in paths}
    return r
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
