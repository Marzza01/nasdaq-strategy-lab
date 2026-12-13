"""Section 489: review-ready, non-adjudicated Protected High/Low evidence index."""
from pathlib import Path
from collections import Counter
import csv,json
from fede_protected_swing_source_crosswalk476 import QUEUE, DECISION_FIELDS, REVIEW_FIELDS, EXPECTED
from fede_protected_swing_data_readiness477 import digest
ROOT=Path(__file__).resolve().parent
R=ROOT/'reports'
OUT=R/'fede_protected_swing_closure_packet_section489_2026-12-13.json'
CSV=R/'fede_protected_swing_review_worklist_section489_2026-12-13.csv'
FIELDS=DECISION_FIELDS+REVIEW_FIELDS
# A technical finding is not a source adjudication. Original case keys never change.
def check_links(reports,paths):
    for child,parent in ((478,477),(479,478),(480,479),(482,481),(485,484),(486,485),(487,486)):
        if reports[child]['parent_sha256']!=digest(paths[parent]):raise ValueError(f'Broken parent {child}/{parent}')
    if reports[480]['source_crosswalk_sha256']!=digest(paths[476]):raise ValueError('Crosswalk changed')
    for child,parents in ((481,(480,)),(483,(482,481,479)),(484,(481,)),(488,(487,485,481))):
        for parent in parents:
            if reports[child]['inputs'][paths[parent].name]!=digest(paths[parent]):raise ValueError(f'Broken input {child}/{parent}')
def case_map(report):
    rows=report['cases']
    result={r['event_id']:r for r in rows}
    if len(rows)!=len(result):raise ValueError('Duplicate case')
    return result
def field(status,sections,evidence,missing,anchors):
    return dict(status=status,sections=sections,evidence=evidence,missing=missing,historical_anchors=anchors,source_decision=None)
def build():
    paths={}
    for section in range(475,489):
        matches=list(R.glob(f'fede_protected*section{section}_2026-12-13.json'))
        if len(matches)!=1:raise ValueError(f'Expected one section {section}')
        paths[section]=matches[0]
    reports={s:json.loads(p.read_text(encoding='utf-8')) for s,p in paths.items()}
    for s,d in reports.items():
        if d['section']!=s or d.get('trade_signals',0)!=0 or d.get('live_orders',0)!=0 or d.get('backtest_trades',0)!=0:raise ValueError('Source promotion or identity mismatch')
    check_links(reports,paths)
    if digest(QUEUE)!=EXPECTED['queue']:raise ValueError('Manual queue changed')
    with QUEUE.open(encoding='utf-8-sig',newline='') as f:q=list(csv.DictReader(f))
    if len(q)!=6 or len({r['event_id'] for r in q})!=6:raise ValueError('Queue identity')
    if any(r['review_status']!='pending' or any(r[k].strip() for k in FIELDS) for r in q):raise ValueError('Manual decision already present')
    maps={s:case_map(reports[s]) for s in range(477,489)}
    ids={r['event_id'] for r in q}
    for s in (477,478,479,480,481):
        if set(maps[s])!=ids:raise ValueError(f'Cohort mismatch {s}')
    for s in (482,483,484,485,486,487,488):
        if not set(maps[s])<=ids:raise ValueError(f'Unexpected cases {s}')
    anchors=reports[476]['sources']
    if reports[476]['source_selector_certified'] or reports[476]['symmetric_rule_confirmed']:raise ValueError('Unexpected source promotion')
    source_index={
      'high':dict(video_id=anchors['day26_protected_high']['video_id'],spans=['15:30-16:41','17:12-18:05'],role='historical bearish example; SMT expiry separate'),
      'smt':dict(video_id=anchors['day47_smt_hierarchy']['video_id'],spans=['20:19-21:46'],role='historical HTF/external liquidity and abstention'),
      'low':dict(video_id=anchors['july_2025_four_step_checklist']['video_id'],spans=['15:00-16:00','21:30-22:10'],role='historical bullish checklist; negative no-sweep example')}
    cases=[]
    for r in q:
        event=r['event_id']; day=r['trading_date']; direction=r['direction']
        a,b,c,d=(maps[s][event] for s in (477,479,480,481))
        if a['decision_et']!=r['decision_et'] or d['decision_et']!=r['decision_et'] or a['direction']!=direction or d['direction']!=direction:raise ValueError('Original cutoff changed')
        if a['common_1m_rows']!=1380 or b['records']!=c['records']:raise ValueError('Unexpected coverage')
        pair_rows=[x for x in reports[480]['rows'] if x['event_id']==event]
        if len(pair_rows)!=b['records']:raise ValueError('Candidate count mismatch')
        pair_summary=dict(records=b['records'],exact=b['exact'],newly_pairable=b['newly_pairable'],unpaired=b['still_unpaired'],
            one_sided_wick=sum(x['one_sided_wick_at_decision'] for x in pair_rows),one_sided_close=sum(x['one_sided_close_at_decision'] for x in pair_rows),
            swept_origin_matches=c['same_reference_origin'],
            swept_origin_pairable=sum(x['swept_reference_origin_match'] and x['pairable'] for x in pair_rows))
        if pair_summary['exact']+pair_summary['newly_pairable']+pair_summary['unpaired']!=pair_summary['records']:raise ValueError('Pair partition')
        high=maps[482].get(event); obj=maps[483].get(event); low=maps[484].get(event); alt=maps[485].get(event); risk=maps[488].get(event)
        if bool(high)!=bool(obj) or bool(low)!=bool(alt) or bool(alt)!=bool(risk):raise ValueError('Incomplete detailed branch')
        version='high' if direction=='short' else 'low'
        fields={}
        fields[FIELDS[0]]=field('technical_evidence' if obj or low else 'context_only',[477]+([483] if obj else [484] if low else []),
            dict(prewindow_context=a['prewindow_context_status'],geometry=obj['htf_geometry'] if obj else low['prior_daily_close_geometry'] if low else None),
            'Select source-defined HTF trend/Daily Bias at original cutoff; distinguish historical geometry from 2026 rule.',[version,'smt'])
        fields[FIELDS[1]]=field('coverage_gap' if not c['reference_available'] else 'technical_evidence',[475,480],
            dict(reference_name=c['reference_name'],reconstructed=c['reference_reconstructed'],origin_records=c['same_reference_origin']),
            'Verify prior-week calendar/coverage and level where needed; identify source-selected external swing rather than range boundary.', ['smt'])
        fields[FIELDS[2]]=field('technical_evidence',[478,479,480],pair_summary,
            'Confirm original NQ/ES instruments, same-swing identity, timeframe and whether divergence is at selected external liquidity.', ['smt'])
        fields[FIELDS[3]]=field('dependency_open',[476,479,480],
            dict(one_sided_wick=pair_summary['one_sided_wick'],one_sided_close=pair_summary['one_sided_close']),
            'Requires both a source-selected HTF direction and external SMT; no alignment assigned.', ['high','smt'])
        fields[FIELDS[4]]=field('technical_evidence',[481],
            {k:d[k] for k in ('contacts','preexisting_aligned_intact','clean_exit','new_close','close_after_clean_exit')},
            'Select relevant POI and causal structure; no clean comparator or missing comparator proves source pass/fail.', [version])
        endpoint=high['endpoint'] if high else low['endpoint'] if low else None
        fields[FIELDS[5]]=field('technical_evidence' if endpoint else 'context_only',[482] if high else [484] if low else [475,481],
            endpoint,'Select protected endpoint, exact stop reference, buffer and invalidation. No symmetric rule inferred.',[version])
        fields[FIELDS[6]]=field('technical_evidence' if obj else 'dependency_open',[483] if obj else [476,481],
            dict(points=len(obj['objective_candidates']),persistent_wick_records=len(obj['persistent_wick_records'])) if obj else None,
            'Select intended objective before deciding SMT expiry; separate expiry from protected-swing invalidation.', ['high','smt'])
        fields[FIELDS[7]]=field('historical_source_only',[476],dict(other_mentor_failed_bos_distinct=True),
            'Historical attribution supported; case-specific exclusion and definitive 2026 scope not adjudicated.', ['high'])
        fields[FIELDS[8]]=field('historical_source_only',[476]+([482] if high else []),
            dict(source_frames_indexed=True,local_case_charts=len(high['local_charts']) if high else 0),
            'Independent visual adjudication linking original source examples to the case; local charts are not original source frames.',[version,'smt'])
        fields[FIELDS[9]]=field('historical_source_only',[476],dict(auto_captions=True,independent_audio_verified=False),
            'Independently verify relevant audio span and terminology; captions alone are not audio certification.',[version,'smt'])
        fields[FIELDS[10]]=field('dependency_open',[477,480,481],None,
            'Record reviewer rationale only after resolving selected source evidence; retain blank manual queue.',[version,'smt'])
        if set(fields)!=set(FIELDS):raise ValueError('Incomplete review fields')
        priority='A' if high or (alt and low['historical_tf_sequence_candidates']) else 'B'
        alt_packet=None
        if alt:
            cut=alt['cutoff_et']
            if any(maps[s][event]['cutoff_et']!=cut for s in (486,487,488)):raise ValueError('Variant cutoff mismatch')
            alt_packet=dict(cutoff_et=cut,ifvg_timeframe=alt['ifvg_timeframe'],
                distinct_from_original=cut!=r['decision_et'],sections=[484,485,486,487,488],
                episode_count=len(alt['same_reference_episodes']),clean_poi_count=len(alt['clean_pois']),
                unreached_objectives=maps[487][event]['unreached_levels'],stop_reference_count=len(risk['stop_references']),
                scope='historical checklist comparator only; not merged into original case fields')
        cases.append(dict(event_id=event,trading_date=day,direction=direction,original_decision_et=r['decision_et'],
            priority=priority,priority_basis='detailed geometry supports focused source comparison' if priority=='A' else 'missing comparator or coverage; keep unresolved',
            historical_variant=alt_packet,fields=fields,review_status='pending'))
    return dict(section=489,inputs={paths[s].name:digest(paths[s]) for s in paths},queue_sha256=digest(QUEUE),source_index=source_index,
        cases=cases,summary=dict(cases=len(cases),original_fields=sum(len(c['fields']) for c in cases),
            field_statuses=dict(Counter(x['status'] for c in cases for x in c['fields'].values())),
            priority_A=sum(c['priority']=='A' for c in cases),priority_B=sum(c['priority']=='B' for c in cases),
            historical_alternatives=sum(bool(c['historical_variant']) for c in cases),distinct_earlier_cutoffs=sum(bool(c['historical_variant'] and c['historical_variant']['distinct_from_original']) for c in cases),
            source_adjudications=0),
        limitations=['Read-only closure index over sections 475-488; no new source viewing or audio verification.',
            'Evidence statuses and priorities organize manual review, not a model gate or trade recommendation.',
            'Alternative July 2m cutoff not substituted for original 5m case. All 66 original manual fields remain blank.',
            'No source selector certified, no native data authenticated, no G1/G2 closure.'],trade_signals=0,live_orders=0,backtest_trades=0)
def worklist(report):
    for c in report['cases']:
        for key,x in c['fields'].items():
            yield dict(event_id=c['event_id'],original_decision_et=c['original_decision_et'],priority=c['priority'],field=key,
                status=x['status'],sections=';'.join(map(str,x['sections'])),historical_anchors=';'.join(x['historical_anchors']),
                missing=x['missing'],source_decision='')
if __name__=='__main__':
    r=build()
    if OUT.exists() or CSV.exists():raise FileExistsError('Review output exists')
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    rows=list(worklist(r))
    with CSV.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    print(json.dumps(r['summary'],indent=2),flush=True)
    for c in r['cases']:print(c['trading_date'],c['priority'],c['historical_variant'],flush=True)
