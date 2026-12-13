"""Section 501: opt-in M2 trigger-clock review and August source-case ordering."""
from pathlib import Path
from datetime import datetime,timedelta
import json
from hashlib import sha256
from fede_m2_sequence416 import review as legacy,case,PUBLIC as M2,CAPTION_SHA
from fede_m1_source_acceptance429 import PUBLIC as M1
from fede_m3_sequence419 import PUBLIC as M3
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_ifvg_version_scope import cues,window
from fede_local_journal_store import digest
ROOT=Path(__file__).resolve().parent
CAP=ROOT/'reports/_source_caption_temp/IzV6U0RjU7k.es.vtt'
OUT=ROOT/'reports/fede_august_trigger_clock_section501_2026-12-13.json'

def timing(base):
    cut=datetime.fromisoformat(base['cut'])
    close=base['chronology']['close']
    when=datetime.fromisoformat(close) if close is not None else None
    if cut.utcoffset() is None or (when is not None and (when.utcoffset() is None or when>cut)):
        raise ValueError('Invalid trigger clock')
    fresh=when==cut
    status='unobserved' if when is None else 'at_cut' if fresh else 'historical'
    return dict(status=status,strict_close_at=close,cut=base['cut'],
        age_seconds=int((cut-when).total_seconds()) if when is not None else None,
        legacy_comparison_ready=base['geometry_review']['comparison_ready'],
        fresh_snapshot_comparison_ready=fresh and base['geometry_review']['comparison_ready'],
        additional_blocker=None if fresh else 'strict_close_not_at_snapshot_cut',
        source_expiry_certified=False)

def review(**q):
    base=legacy(**q)
    result=dict(format='fede_august_m2_trigger_clock/v1',legacy_review_sha256=base['review_sha256'],
        timing=timing(base),legacy_geometry_blockers=base['geometry_review']['blockers'],
        manual_blockers=base['manual_review']['blockers'],source_model_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def source_case_order():
    raw=CAP.read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError('Caption identity changed')
    c=cues(raw)
    spans=[(790,815,('se dieron las dos','perdieron','otra posibilidad')),
        (960,1000,('tercera variable','primera variable','manipula un','9:30')),
        (1000,1045,('del 20','del 19','variable n')),
        (1100,1140,('ya tomamos','variable dos','stop loss'))]
    for a,b,terms in spans:
        if not all(t in window(c,a,b) for t in terms):raise ValueError(f'Missing caption anchor {a}-{b}')
    return dict(video_id='IzV6U0RjU7k',caption_sha256=CAPTION_SHA,
        spans=[list(x[:2]) for x in spans],aug20_reported_models=['M1','M3'],
        aug19_m2_reported=True,aug19_m1_description='not a very good M1 trade described; exact no-entry not established',
        co_occurrence_not_execution=True,missed_fallback_rule_certified=False,
        independent_audio_review=False)

def bind(r,key):
    if digest({k:v for k,v in r.items() if k!=key})!=r[key]:raise ValueError('Case identity changed')
def build():
    source=source_case_order()
    a,b,c=[json.loads(p.read_text(encoding='utf-8')) for p in (M1,M2,M3)]
    if [x['section'] for x in (a,b,c)]!=[429,416,419]:raise ValueError('Report identities')
    if any(x['caption_sha256']!=CAPTION_SHA for x in (a,b,c)):raise ValueError('Source identity')
    rows=[];timeline=[]
    for sym in ('NQ','MNQ'):
        for day in ('17','20'):bind(a['results'][sym][day],'case_sha256')
        bind(c['cases'][sym],'review_sha256')
        before=a['results'][sym]['20']['cut'];after=c['cases'][sym]['cut']
        if datetime.fromisoformat(before)>=datetime.fromisoformat(after):raise ValueError('Case chronology')
        timeline.append(dict(instrument=sym,m1_cut=before,m3_context_cut=after,
            elapsed_seconds=int((datetime.fromisoformat(after)-datetime.fromisoformat(before)).total_seconds()),
            m1_case_sha256=a['results'][sym]['20']['case_sha256'],m3_review_sha256=c['cases'][sym]['review_sha256'],
            m3_trigger_available=c['cases'][sym]['trigger'] is not None,earlier_m1_absence=None,prior_execution=None,source_eligibility=None))
        for n in (166,167,168,169,170):
            q=case(sym,n)
            # Artificial declarations exercise only the engineering contract; no actual source labels.
            def assertion(v):return dict(value=v,available_at=q['cut'],evidence_ref='synthetic assertion for contract test')
            q['context'].update(opportunities=dict(M1=assertion('no_entry'),M2=assertion('available'),M3=None),
                trade_taken=assertion(False),day_suitable=assertion(True),coverage=assertion('complete_reconciled'),
                conditions={'M2':{k:assertion('confirmed') for k in SHARED+SPECIFIC['M2']}})
            rows.append(dict(instrument=sym,completed_minutes=n,synthetic_manual_assertions=True,review=review(**q)))
    return dict(section=501,inputs={p.name:sha256(p.read_bytes()).hexdigest() for p in (M1,M2,M3)},
        source=source,aug20_case_order=timeline,m2_clock_comparisons=rows,
        summary=dict(rows=len(rows),legacy_ready=sum(r['review']['timing']['legacy_comparison_ready'] for r in rows),
            fresh_ready=sum(r['review']['timing']['fresh_snapshot_comparison_ready'] for r in rows),
            historical_ready=sum(r['review']['timing']['legacy_comparison_ready'] and r['review']['timing']['status']=='historical' for r in rows)),
        limitations=['Exposed correlated NQ/MNQ archives, not independent source cases or holdout.',
            'Artificial manual declarations isolate a contract gap; no adjudication or entry validity inferred.',
            'Fresh-only diagnostic is an opt-in engineering convention, not a universal Fede expiry rule.',
            'Aug20 context cutoff is not a native M3 trigger or authenticated source decision. Earlier M1 absence and execution remain unknown.',
            'Legacy outputs, V1/V2 and persisted dossiers unchanged; no broker or native data acquisition.'],
        source_model_certified=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
    print(r['summary'],flush=True)
