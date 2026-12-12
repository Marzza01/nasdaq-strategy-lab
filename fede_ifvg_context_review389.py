"""Historical context distinctions, not executable IFVG exceptions."""
from hashlib import sha256
import json
from fede_m1_ifvg_source_review388 import PUBLIC as PARENT,ROOT,read,hashfile,POLICY_SHA256
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026
PUBLIC=ROOT/"reports/fede_ifvg_context_review_section389_2026-12-12.json"
DIR=ROOT/"reports/_source_video_temp/section389"
VISUAL=ROOT/"reports/fede_historical_visual_scope_section207_2026-12-10.json"
EXCEPTION=ROOT/"reports/fede_ifvg_cross_source_exception_section251_2026-12-10.json"
LIB=ROOT/"Fede/Source_Library/IFVG_Playlist_2024"
CLIPS={
"mss":("rg6Pk9doyAU","rg6Pk9doyAU_context207.mp4","ac35c223ba9d9c43da16f9f086a62808aaab5707bb5a06ce199aec29114b79d0",[1230,1295]),
"reentry":("8S2r0eqPt4g","8S2r0eqPt4g_context251.mp4","3337663fc95cd58d9b1802daed64400df1315c6d34b4aacfea5f65c19dbb64e3",[446,478]),
"bpr":("8S2r0eqPt4g","8S2r0eqPt4g_context207.mp4","44f112bb6f8e77ee5afdcb4d071bd0814f621416dd229d9936cdd47acafddb92",[640,692])}
FRAMES={
"mss":{33:"13b1ab222fa7ada8ff542216ae8df647aafd36921899673b25bea8f33850eec3",35:"c93b7ef0f0ed977b0619f8500372c2f49bd8364adcebf4189b5270968cf2ad9c",37:"d07295d7082c73c47baa5e2e1d6b1e6a89e2bea016d89a5da44f64936905365f",39:"c248b1f2d2dbb623480154ed0500d4281ee52037c75118cfa1933cd83874ab33",41:"f66390c9b580b57e88406ee5ee891bd6001c0d895b6140dd8e842af4d5cae71b",46:"cfb048444793b65c873ec80781800d13d1700fb0f2ab17bb7153ed2481a0dafa"},
"reentry":{10:"5a78e110289ebc6a97ce1729cf9ad8a99dcd941f0c5c5b01d490389735fc2365",12:"8134596f7b348949e6c3f5483d970aca85a9d6cb664572a3e33fb8d64ad0f1f8",14:"0ed4168328b968ac6af70c8cc0795ba8b4c6be2c0f198967220190ba49b7ebfa",15:"5f5019a9ec79184000b569e26378579da61773ec993cacea3257dadb33a5c5ff",17:"52114944c2d2182d67adfb3ed13c638377a623ea39d5f527209b7985fe563d55",18:"cd96c4ff47cfc40c6bbd8ffc97343cd57e80fc95aab89db147c523afea5e6388"},
"bpr":{1:"58932f7b05a9e07fc1d15ce2ed0b1adad5c1f3f679ffcced45ed3b8af61aba97",3:"6deadc139f12182f6c46e5e30d1be7ffc039901badb0cd16598496dd85a9edcd",5:"f8dc88ef7fd8020f4b57c6f761632e25de5fe43363cad14fe96021b55a1ddb8c",7:"491ec9920f90b84e75de19920bbb0ea028d3583750fdb7ceb4092425bea68446",10:"d53fd7bdce4b118bb75ed07c427665af6366041d639f78c3130fcebf681e6979",12:"bbb240383e91185f5040e745dbdb27fa7f090632897a689dcbb28a74c6a6c770"}}
TRACKS={"rg6Pk9doyAU":"4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed","8S2r0eqPt4g":"f3372dc6eeab011696a4ddbb53e3b55033bc22867dc7e5a344c6457f8b906aaf"}
CASES=[
dict(id="mss",instrument="SPX500USD",date="2023-12-12",visible_tf_minutes=5,caption_tf_minutes=3,caption_seconds=[1236,1285],
    observation_groups=[([33,35],"Recovery body inside upper rectangle; MSS line remains above."),([37,39,41,46],"Later visible bullish body extends beyond rectangle; MSS line remains above displayed highs. No position drawing in these six samples.")],
    interpretation="Separate marked FVG and MSS levels; captions mention wick then MSS, but cannot align exact referent. Body crossing visible by +37; sampled interval not proof of first trigger.",
    missing=["exact gap triplet","isolated wick-only accepted decision","audio-aligned referent","complete prior opportunities"]),
dict(id="reentry",instrument="SPX500USD",date="2024-01-10",visible_tf_minutes=3,caption_tf_minutes=3,caption_seconds=[440,490],
    observation_groups=[([10,12,14,15],"SSL and 50% equilibrium overlay; no position drawing; latest blue candle small body and upper wick."),([17,18],"Long tool visible near latest candles; selection/anchor presentation changes; exact FVG not outlined.")],
    interpretation="Captions explicitly discuss contextual reentry, discount, wick invalidation, possible entry before expected MSS, then 5m MSS confluence. This is not proof of a universal first-entry rule or a mandatory ordering.",
    missing=["exact selected FVG","whether candle completed","explicit accepted entry clock","prior position and actual execution"]),
dict(id="bpr",instrument="XAUUSD",date="2023-12-28",visible_tf_minutes=60,caption_tf_minutes=None,caption_seconds=[610,665],
    observation_groups=[([1,3,5],"Selected upper rectangle between separate HIGH and MSS annotations."),([7],"Rectangle visibly expanded downward."),([10,12],"Rectangle narrowed again and deselected; no unique opposing FVG triplets labeled.")],
    interpretation="Captions discuss daily high without close beyond previous candle, 4h/1h structure, wick crossing FVG, another imbalance and BPR as context. Changing rectangle is an illustration, not fixed detector geometry.",
    missing=["full 620-639 visual passage (cached request begins 640)","opposing FVG triplets","exact spoken BPR/VPR distinction","source selection/expiry and entry rule"])]
def validate_cases(cases):
    if [c["id"] for c in cases]!=list(CLIPS):raise ValueError("Missing case")
    for c in cases:
        if sorted(t for ts,_ in c["observation_groups"] for t in ts)!=sorted(FRAMES[c["id"]]) or not c["missing"]:raise ValueError("Incomplete observations")
        if any(c.get(k) is not None for k in ("source_accepted_trigger","source_gap_identity","certified_wick_exception","source_decision_time")):raise ValueError("Unsupported promotion")
    return [dict(c,observation_groups=[[ts,obs] for ts,obs in c["observation_groups"]],source_accepted_trigger=None,source_gap_identity=None,certified_wick_exception=None,source_decision_time=None) for c in cases]
def build():
    p=read(PARENT);v=read(VISUAL);e=read(EXCEPTION)
    if digest(p)!="19df49dd72ea453cdb6a744221044a90e3d074859cc952bcf1a0ee8d1075d603" or p["policy_sha256"]!=POLICY_SHA256 or IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:raise ValueError("Frozen policy changed")
    if v["definitive_2026_rule_confirmed"] or e["historical_wick_exception_confirmed"]:raise ValueError("Unsupported promotion")
    tracks={}
    for vid,h in TRACKS.items():
        path=LIB/f"{vid}.es-orig.vtt"
        if hashfile(path)!=h:raise ValueError("Caption identity")
        tracks[vid]=cues(path.read_bytes())
    tests=[("rg6Pk9doyAU",1253,1279,("por lo menos la mecha","market structor shift")),("8S2r0eqPt4g",445,490,("zona de descuento","buscando una reentrada","mecha invalido","market structor shift en 5 minutos")),("8S2r0eqPt4g",619,654,("4 horas o en una hora","esta mecha la atraves","bpr"))]
    for vid,a,b,terms in tests:
        if not all(t in window(tracks[vid],a,b) for t in terms):raise ValueError("Caption anchor missing")
    refs=[]
    for name,(vid,filename,h,requested) in CLIPS.items():
        if hashfile(DIR.parent/filename)!=h:raise ValueError("Clip identity")
        for t,fh in FRAMES[name].items():
            f=DIR/f"{name}_{t}.jpg"
            if hashfile(f)!=fh:raise ValueError("Frame identity")
            refs.append(dict(case=name,video_id=vid,clip=filename,clip_sha256=h,requested_source_seconds=requested,clip_relative_second=t,frame_sha256=fh,path=f.relative_to(ROOT).as_posix()))
    return dict(section=389,parent_sha256=digest(p),historical_reports={VISUAL.name:digest(v),EXCEPTION.name:digest(e)},caption_hashes=TRACKS,frames=refs,cases=validate_cases(CASES),frame_count=len(refs),distinct_instrument_date_cases=3,
        extraction_recipe="ffmpeg -ss CLIP_OFFSET -i CLIP -frames:v 1 -vf scale=1280:-2 -q:v 3",
        clip_offsets_are_exact_source_timestamps=False,independent_audio_review=False,historical_general_body_close_retained=True,
        historical_reentry_context_supported=True,historical_wick_exception_confirmed=False,bpr_vpr_equivalence_confirmed=False,definitive_2026_rule_confirmed=False,
        policy_sha256=POLICY_SHA256,matrix_version=94,official_results_changed=False,execution_authorized=False,backtest_trade=False)
if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8");print("REVIEW",r["frame_count"],r["distinct_instrument_date_cases"],digest(r),flush=True)
