"""Version-scoped CISD evidence and explicit closed-bar level comparisons."""
from pathlib import Path
from datetime import timedelta
from hashlib import sha256
import json,re
from fede_ifvg_version_scope import cues,window
from fede_2026_october_profile import clock,normalize,REPORT,REPORT_SHA
from fede_2026_bound_context_review import digest
from fede_october_native_data414 import MONTHS,PUBLIC as COVERAGE_REPORT,file_hash
from fede_2026_subminute_coverage import aggregate_complete
from fede_local_journal_backup import write_new

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_cisd_scope_section424_2026-12-12.json"
CAP=ROOT/"reports/_source_caption_temp"
TRACKS={
 "day34":("9p50OI_ZkOQ.es.vtt","3ced6c0631b3bc6f7a0ffad16049c63a0b35159a1f7428494edb9c0e4baa58c7"),
 "live2025":("QurhLU2tpns.es-orig.vtt","cb0e281a28ace7c26cda1cc933c32ab5c4984859cc76811bf89a4d8300a59750"),
 "checklist2025":("1lyqcNHUeo8.es-orig.vtt","0fcf02f451be7cd2355daedc99e997bd0c51dcad73082025cfeedb9ecab2dee9"),
 "august":("IzV6U0RjU7k.es.vtt","d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"),
 "oct28":("section409/f95Gt3-iIvo.es-orig.vtt","01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c"),
 "oct16":("section409/rah441q2CXU.es-orig.vtt","abbf89cc6d61e5be65ca82e1a00d94bfb936990b446bd866b1d6e21d40c0c2e4"),
 "oct7":("section409/UXuipmK4MYw.es-orig.vtt","8e7f0f6647dbfefac7a458edfefd3b282d50f33d186c7c16caf8a566f2984608"),
 "nov29":("section409/hJFPiL8V-l0.es-orig.vtt","64516db33e80dd4b00b83d838aba7ad679cd68405609f245295db24d1fbcb5cc")}
def documentary():
    rows={}
    for k,(name,h) in TRACKS.items():
        p=CAP/name
        if not p.exists():
            matches=[p for p in CAP.rglob(Path(name).name) if sha256(p.read_bytes()).hexdigest()==h]
            if not matches:raise ValueError("Missing source identity: "+k)
            p=matches[0]
        raw=p.read_bytes()
        if sha256(raw).hexdigest()!=h:raise ValueError("Source identity mismatch: "+k)
        rows[k]=cues(raw)
    checks=[
       ("day34",58,115,("se toma de la apertura","order block")),
       ("day34",205,245,("el cierre de la","primera vela bajista")),
       ("live2025",1260,1290,("serie de","toma de liquidez","order flow")),
       ("checklist2025",0,180,("ocho o 10 conceptos","changing state ofeli")),
       ("oct28",543,568,("agregar","cerrar por encima","rompe este high","change state of delivery","30 segundos")),
       ("oct28",569,600,("tres contratos","cerrar","mover el stopl")),
       ("oct28",1045,1075,("quiebre estructura","cierre por encima","dos contratos"))]
    for k,a,b,terms in checks:
        if not all(t in window(rows[k],a,b) for t in terms):raise ValueError("Missing source anchor: "+k)
    pattern=re.compile(r"\bcisd\b|state of delivery|\bsist\b|\bcis[d]?\b|cambio de (estado|entrega)")
    scans={k:dict(cues=len(rows[k]),matching_cue_count=sum(bool(pattern.search(s)) for _,s in rows[k]),
                    matching_seconds=sorted({t for t,s in rows[k] if pattern.search(s)}))
           for k in ("august","oct7","oct16","oct28","nov29")}
    return dict(source_tracks={k:h for k,(_,h) in TRACKS.items()},anchors=[dict(track=k,seconds=[a,b]) for k,a,b,_ in checks],
        historical=dict(ob_open_documented=True,last_opposing_close_documented=True,series_displacement_documented=True,canonical_anchor=None),
        july2025=dict(previous_stacked_checklist_included_cisd=True,mandatory_current_rule_not_established=True),
        august2026=dict(explicit_mandatory_cisd_confirmed=False),
        october28=dict(cisd_mentioned=True,span=[543,568],role="contextual potential scale-in confirmation",
           close_above_point_or_break_high_discussed=True,waits_for_close_and_inspects_30s=True,
           subsequent_addition_and_stop_discussed=True,actual_fill_verified=False,exact_cisd_reference=None,
           strict_close_vs_wick_universal_rule=None,mandatory_initial_entry=False,mandatory_addition=False),
        scans=scans,negative_search_is_not_proof_of_absence=True,source_audio_or_chart_for_october_cisd_verified=False,
        august_rule_changed=False,source_cisd_certified=False)

def compare(q):
    if set(q)!={"tape","side","series_start","series_end","high_low_reference","freeze"}:raise ValueError("Exact CISD comparator request required")
    t=q["tape"];side=q["side"]
    if type(side) is not int or side not in (-1,1):raise ValueError("Explicit side required")
    provenance=t["provenance"]
    if provenance not in ("declared_native_closed_bars","synthetic_test","derived_complete_10s"):raise ValueError("Explicit provenance required")
    if provenance=="derived_complete_10s" and t["cadence_seconds"] not in (30,60):raise ValueError("Cannot derive 15s from 10s")
    # Reuse strict closed-bar normalization, preserving the actual declared provenance separately.
    normalized=dict(t,provenance="declared_native_closed_bars" if provenance=="derived_complete_10s" else provenance,
                    formation_bar=(clock(t["start"])+2*timedelta(seconds=t["cadence_seconds"])).isoformat())
    rows,start,cut,step,_=normalize(normalized)
    def idx(key):
        dt=clock(q[key]);i=(dt-start)//step
        if dt!=start+i*step or not 0<=i<len(rows):raise ValueError("Reference outside closed prefix")
        return i
    a,b,h=map(idx,("series_start","series_end","high_low_reference"));freeze=clock(q["freeze"])
    if not a<=b or not max(b,h)+1<=len(rows) or freeze!=start+(b+1)*step or start+(h+1)*step>freeze:
        raise ValueError("Reference must be available at freeze")
    if any(side*(r["close"]-r["open"])>=0 for r in rows[a:b+1]):raise ValueError("Opposing series required")
    levels={"first_opposite_open":(rows[a]["open"],freeze),
        "last_opposite_open":(rows[b]["open"],freeze),"last_opposite_close":(rows[b]["close"],freeze),
        "selected_high_low":(rows[h]["high" if side==1 else "low"],freeze)}
    if b+1<len(rows):levels["next_completed_open"]=(rows[b+1]["open"],start+(b+2)*step)
    else:levels["next_completed_open"]=(None,None)
    result={}
    for name,(px,available) in levels.items():
        obs=dict(wick=None,strict_close=None,directional_close=None,equal_close=None)
        if px is not None:
            for j,r in enumerate(rows[b+1:],b+1):
                end=start+(j+1)*step
                if end<available:continue
                w=side*(r["high" if side==1 else "low"]-px)
                c=side*(r["close"]-px)
                for k,ok in (("wick",w>0),("strict_close",c>0),("directional_close",c>0 and side*(r["close"]-r["open"])>0),("equal_close",c==0)):
                    if ok and obs[k] is None:obs[k]=end.isoformat()
        result[name]=dict(offset_from_last_open_ticks=None if px is None else px-rows[b]["open"],
            available_at=None if available is None else available.isoformat(),observations=obs)
    out=dict(format="fede_cisd_reference_comparison/v1",prefix_sha256=digest(rows),cut=cut.isoformat(),
       cadence_seconds=t["cadence_seconds"],provenance=provenance,side=side,freeze=freeze.isoformat(),comparators=result,
       explicit_anchor_selection=True,selected_high_low_is_not_certified_pivot=True,
       source_anchor_selected=None,source_cisd_confirmed=False,source_addition_confirmed=False,provider_authenticated=False,
       execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,review_sha256=digest(out))

def historical_case():
    import pandas as pd
    p=MONTHS/"cme.mnq.bars.10s.2026-10.parquet"
    cov=json.loads(COVERAGE_REPORT.read_text(encoding="utf-8"))
    if file_hash(p)!=cov["source_files"][p.name]:raise ValueError("Archive identity mismatch")
    a=clock("2026-10-09T14:09:00+00:00");b=clock("2026-10-09T14:15:30+00:00")
    x=pd.read_parquet(p);x=x[(x.ts>=a)&(x.ts<b)];f,_=aggregate_complete(x,30)
    bars=[dict(timestamp=t.isoformat(),**{k+"_ticks":int(round(v[k]*4)) for k in ("open","high","low","close")}) for t,v in f.iterrows()]
    if any(abs(float(v[k])*4-r[k+"_ticks"])>1e-8 for (_,v),r in zip(f.iterrows(),bars) for k in ("open","high","low","close")):raise ValueError("Off tick grid")
    return dict(tape=dict(instrument="MNQ",feed_id="local HFD 10s archive",provenance="derived_complete_10s",
           cadence_seconds=30,start=a.isoformat(),cut=b.isoformat(),bars=bars),side=1,
        series_start=a.isoformat(),series_end="2026-10-09T14:11:00+00:00",high_low_reference="2026-10-09T14:11:00+00:00",
        freeze="2026-10-09T14:11:30+00:00")

def build():
    if digest(json.loads(REPORT.read_text(encoding="utf-8")))!=REPORT_SHA:raise ValueError("Parent report mismatch")
    q=historical_case()
    return dict(section=424,documentary=documentary(),market_comparison=compare(q),
       market_date="2026-10-09",market_example_is_not_source_cisd_passage=True,raw_prices_published=False,
       source_model_certified=False,official_results_changed=False,execution_authorized=False)
if __name__=="__main__":
    r=build();write_new(PUBLIC,json.dumps(r,indent=2).encode("utf-8"));print(json.dumps(r["market_comparison"],indent=2))
