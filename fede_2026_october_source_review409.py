"""Later 2026 primary-source intake. Do not apply October teaching to August replay."""
import json,re
from hashlib import sha256
from unicodedata import normalize,combining
from fede_2026_asia_pm_candidates import ROOT
from fede_2026_bound_context_review import digest
from fede_ifvg_version_scope import cues,window
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

PUBLIC=ROOT/"reports/fede_2026_october_source_review_section409_2026-12-12.json"
DIR=ROOT/"reports/_source_caption_temp/section409"
CHANNEL="UCHy4HPyx9VoLHNWGlCKj0Xw"
TRACKS={
"f95Gt3-iIvo":("20261028",1773,"01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c"),
"hJFPiL8V-l0":("20261129",913,"64516db33e80dd4b00b83d838aba7ad679cd68405609f245295db24d1fbcb5cc"),
"rah441q2CXU":("20261016",1129,"abbf89cc6d61e5be65ca82e1a00d94bfb936990b446bd866b1d6e21d40c0c2e4"),
"UXuipmK4MYw":("20261007",1153,"8e7f0f6647dbfefac7a458edfefd3b282d50f33d186c7c16caf8a566f2984608")}
CLAIMS=[
("rah441q2CXU",494,513,("direccion del dia","1 dia, 4 horas, 1 hora","vela del dia anterior","liquidez"),
 "daily_context","Pre-opening daily direction: D1, H4, H1, prior daily close and liquidity. No exact formula or conflict priority."),
("rah441q2CXU",529,541,("gap que queda invalidado por el cierre","de una vela contraria"),
 "entry_confirmation","Opposite candle close explicitly described. Exact far edge, midpoint, equality and candle-color definition not specified."),
("rah441q2CXU",543,553,("un solo modelo de entrada","continuacion de la tendencia"),
 "trend_scope","Trend continuation emphasis; not a statement abolishing the August M3 retracement model."),
("rah441q2CXU",567,578,("apertura tenga alguna","toma de liquidez y luego un ifbg","a favor de la tendencia"),
 "opening_sequence","Opening manipulation/liquidity then IFVG with trend alignment in summarized October framework."),
("rah441q2CXU",584,600,("ventana de 40 minutos","primer ifbg","9:30 y 10:15"),
 "timing","First IFVG after Nasdaq open, explicitly 09:30-10:15 NY. Spoken 40 minutes differs from literal 45-minute span; boundary inclusion not specified."),
("f95Gt3-iIvo",145,154,("liquidar y reaccionar","dar un ifbg","tres patrones"),
 "setup_context","Liquidity, FVG reaction and IFVG reiterated."),
("f95Gt3-iIvo",203,223,("primera vela","dos for apps","no importa","muy buen trade"),
 "path_exception","Two gaps mentioned and treated as immaterial in this particular narrated trade; exact relationship to August single-path requirement unclear."),
("f95Gt3-iIvo",271,295,("agregando contratos","de 30 segundos","uno de 15","dos contratos mas"),
 "scaling_example","Narrated 15s entry, possible additional contracts upon 30s invalidation and stop amendment. Not universal sizing."),
("f95Gt3-iIvo",969,990,("15 segundos","un poquito antes","cierra por encima del 50%","a invalidar"),
 "midpoint_early_entry","Bullish 15s example: anticipatory entry and stated close above 50 percent of a zone. ASR wording of object is imprecise; exact zone and bearish symmetry not established."),
("f95Gt3-iIvo",1323,1343,("doll claro","tendencia clara","ifbg perfecto","low protegido","riesgo variable"),
 "variable_risk","Variable risk discussed in favorable context; not imported into August fixed-range assumptions."),
("hJFPiL8V-l0",495,512,("estrategia del ifbg","video","estrategia a detalle"),
 "referral_only","Refers to another detailed strategy video; no new IFVG threshold in this passage.")]

VISUAL={
"rah441q2CXU":("227272a27f9cb4de56c37fc8391fb2bf073ce42dae947d53dc0bc4c2b30fc8d0",[528,602],{
7:"ed7381151becb431204672bab2898f1e51ae51da63cdfc42a406f6d194f3aa37",
14:"678018fe6e1eedca39eb08429c6c22d4b24e88b33c6dc4a9c5152ade671d1ad7",
28:"512ea7e5367cd9a966cf7340f50bc63b32632ca117769f8b00a703f37d110f0a",
45:"daeb97b99b25840267ca2f2bae744ff0cdb9c8fe72fd622c7cedeef72fb5088e",
60:"217bde9f854e59b80dc9c4575383d0d0b99c3a47268c77c1a618c1dc7868fe0f",
68:"d13e35f266a958f5f7c904434a985ab120b63b23fac0badf3fd5845ea8ffe0eb"}),
"f95Gt3-iIvo":("c0a47cb05ff33fbbe382bd61418ed1a918d132c2fa356caa4a05ebd1f7f5149e",[965,992],{
5:"a3a0e6fa66db86843454c51c911767b60a65aefcb8503520baa858c9297b7b59",
9:"8b261a0a92c3fd27374178c19481f6c44a9d68800d8764b7d5046a8e0f9d42bf",
13:"3f2397cbe3cd50c79544a2a4620545e749608fee610eab3a039bd2f6d4e1faa4",
17:"ffea7383ca7d838e6f3299c0de060e792a0b6e27341ba11f95467d63fb266c49",
21:"13169854d5a1549cb8c304e580f74994c7387de164c573004dffdd301deb8799",
25:"cfe8e911ffedbd6670ff0749759579bd9200e7d9cf829579cb5fd39ca87c7ed0"})}

def midpoint_geometry(*,lower_ticks,upper_ticks,visible_price_ticks):
    """Exact derived tick offsets for a manually read drawing, not OHLC or acceptance."""
    if any(type(v) is not int for v in (lower_ticks,upper_ticks,visible_price_ticks)) or lower_ticks>=upper_ticks:
        raise ValueError("Invalid tick geometry")
    width=upper_ticks-lower_ticks;offset=visible_price_ticks-lower_ticks
    return dict(zone_width_ticks=width,visible_price_from_lower_ticks=offset,
                visible_price_to_upper_ticks=width-offset,
                strict_above_midpoint=2*offset>width,strict_above_far_edge=offset>width)

def visual_review():
    d=ROOT/"reports/_source_video_temp/section409";refs={}
    for vid,(h,span,frames) in VISUAL.items():
        if sha256((d/f"{vid}.mp4").read_bytes()).hexdigest()!=h:raise ValueError("Clip identity mismatch")
        for t,fh in frames.items():
            if sha256((d/f"{vid}_{t}.jpg").read_bytes()).hexdigest()!=fh:raise ValueError("Frame identity mismatch")
        refs[vid]=dict(clip_sha256=h,requested_seconds=span,frames={str(t):fh for t,fh in frames.items()})
    return dict(clips=refs,frame_count=12,clip_offsets_exact_source_times=False,
        october_16_visual="IFVG short illustration, speaker and reused August strategy material; not independent source executions or visual proof of exact NY window.",
        october_28_visual=dict(chart_instrument="MNQZ2026",chart_date="2026-10-09",visible_cadence_seconds=15,
            frame_relative_second=13,platform_replay_visible=True,paper_trading_label_visible=True,
            chart_reading="Fibonacci 0 and 100 anchors align approximately with shaded IFVG edges, 50 line inside zone, displayed last price and visible body end above 50 and below 100. Upper wick extends above upper edge. Long drawing overlaps region. Later order ticket and paper/replay order lines visible.",
            derived_ticks=midpoint_geometry(lower_ticks=0,upper_ticks=68,visible_price_ticks=51),
            observed_wick_crosses_upper_edge=True,source_candle_completion_authenticated=False,
            exact_source_gap_triplet=None,source_actual_execution=None,source_decision_clock=None,
            raw_prices_published=False,manual_visual_reading=True),
        independent_audio_review=False)

def norm(s):return "".join(ch for ch in normalize("NFD",s) if not combining(ch))

def build():
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:raise ValueError("August gate unexpectedly promoted")
    rows={};tracks={}
    for vid,(date,count,h) in TRACKS.items():
        raw=(DIR/f"{vid}.es-orig.vtt").read_bytes()
        m=json.loads((DIR/f"{vid}.info.json").read_text(encoding="utf-8"))
        c=cues(raw)
        if sha256(raw).hexdigest()!=h or len(c)!=count or m["id"]!=vid or m["channel_id"]!=CHANNEL or m["upload_date"]!=date:
            raise ValueError("Primary source identity mismatch: "+vid)
        tracks[vid]=c
        rows[vid]=dict(video_id=vid,channel_id=CHANNEL,upload_date=date,title=m["title"],caption_sha256=h,cue_count=count,
             caption_track="es-orig",term_hit_count=sum(bool(re.search(r"ifvg|ifbg|fair value|imbalance|invers[oa]|invalid[ao]|mecha|cuerpo de vela",s)) for _,s in c))
    findings=[]
    for vid,a,b,terms,kind,meaning in CLAIMS:
        if not all(t in norm(window(tracks[vid],a,b)) for t in terms):raise ValueError("Missing caption anchor: "+kind)
        findings.append(dict(video_id=vid,seconds=[a,b],kind=kind,interpretation=meaning,scope="later_2026_documentary_only"))
    return dict(section=409,channel_id=CHANNEL,sources=rows,findings=findings,
        source_scope="four official-channel original automatic caption tracks and two video-only excerpts, later than August strategy",
        visual=visual_review(),
        october_16=dict(opposite_candle_close_explicit=True,exact_invalidation_price=None,
            daily_context_tf=["D1","H4","H1"],prior_daily_close_considered=True,liquidity_considered=True,
            daily_bias_formula=None,ny_window_start="09:30",ny_window_end="10:15",elapsed_minutes=45,spoken_minutes=40,
            exact_window_boundary=None,first_eligible_ifvg_selector=None),
        october_28=dict(midpoint_close_mentioned=True,midpoint_object_ASR_ambiguous=True,context="bullish 15s anticipatory example",
            strict_midpoint_inequality_candidate=True,exact_gap_identity=None,bearish_symmetry_confirmed=False,
            entry_tf_seconds_example=15,additional_confirmation_tf_seconds_example=30,
            two_gap_context_mentioned=True,universal_path_exception_confirmed=False,variable_risk_mentioned=True,
            universal_sizing_rule=None),
        august_model_unchanged=True,october_profile_certified=False,independent_audio_review=False,
        source_acceptance_verified=False,source_feed_authenticated=False,execution_authorized=False,
        trade_signal=False,backtest_trade=False,live_order=False,official_results_changed=False)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2,ensure_ascii=True)+chr(10),encoding="utf-8")
    print("SHA",digest(r))
