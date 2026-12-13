"""Section 507: derived M3 30s diagnostics for verified session dossiers."""
from pathlib import Path
from datetime import datetime,timedelta
from fede_august_session_review422 import run_request,collect,find
from fede_m3_dossier420 import M3Store
from fede_m3_sequence419 import decode_request,half_clock
from fede_2026_ifvg import detect_fvgs, selected_crossing_indices
from fede_day17_19_execution_review import ticks
from fede_2026_bound_context_review import digest as sequence_digest
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new
STEP=timedelta(seconds=30)

def lifecycle(q,trigger):
    cut=half_clock(q['cut']);rows=q['tape']['bars']
    start=half_clock(rows[0]['timestamp'])
    if start+len(rows)*STEP!=cut:raise ValueError('Exact completed 30s prefix required')
    data=[]
    for i,b in enumerate(rows):
        if half_clock(b['timestamp'])!=start+i*STEP:raise ValueError('Noncontiguous 30s prefix')
        o,h,l,c=(ticks(b[k]) for k in ('open','high','low','close'))
        if not 0<l<=min(o,c)<=max(o,c)<=h:raise ValueError('Invalid OHLC')
        data.append(dict(open=o,high=h,low=l,close=c))
    if sequence_digest(dict(origin=start.isoformat(),cut=cut.isoformat(),bars=data))!=trigger['prefix_sha256']:
        raise ValueError('Trigger prefix mismatch')
    selected=half_clock(q['selection']['trigger_formation']);side=q['side']
    g=next((g for g in detect_fvgs(data) if start+g.created_index*STEP==selected and g.direction==-side),None)
    if g is None:raise ValueError('Selected gap absent')
    lo,hi=int(g.lower),int(g.upper)
    near,far=(hi,lo) if side==1 else (lo,hi)
    at=lambda i:(start+(i+1)*STEP).isoformat()
    cross=selected_crossing_indices(data,g)
    wick,close=cross["wick_far"],cross["far_close"]
    first_wick=None if wick is None else at(wick);first_close=None if close is None else at(close)
    if (trigger['formation_bar'],trigger['available_at'],trigger['wick'],trigger['close'])!=(selected.isoformat(),at(g.created_index),first_wick,first_close):raise ValueError('Trigger chronology mismatch')
    out=dict(cadence_seconds=30,formation_bar=selected.isoformat(),formation_available_at=at(g.created_index),
        first_wick=first_wick,first_strict_close=first_close,width_ticks=hi-lo,
        first_overlap=None,first_far_edge_contact=None,first_far_strict_wick=None,
        first_reverse_close=None,first_reinversion_close=None,post_inversion_bars=[],source_expiry=None)
    reversed_once=False
    for i in range(close+1 if close is not None else len(data),len(data)):
        b=data[i];t=at(i);extreme=b['low' if side==1 else 'high']
        overlap=b['low']<=hi and b['high']>=lo
        contact=b['low']<=far<=b['high']
        beyond=side*(extreme-far)<0
        reverse=side*(b['close']-far)<0
        signal=side*(b['close']-near)>0
        for k,v in [('first_overlap',overlap),('first_far_edge_contact',contact),('first_far_strict_wick',beyond),('first_reverse_close',reverse),('first_reinversion_close',reversed_once and signal)]:
            if v and out[k] is None:out[k]=t
        reversed_once=reversed_once or reverse
        out['post_inversion_bars'].append(dict(available_at=t,overlap=overlap,far_edge_contact=contact,
            strict_wick_beyond_far=beyond,full_zone_range=b['low']<=lo and b['high']>=hi,
            close_state='signal_side' if signal else 'original_side' if reverse else 'inside_or_boundary'))
    out['state']='unobserved' if close is None else 'first_close_at_cut' if close==len(data)-1 else 'historical'
    out['intrabar_order_resolved']=False
    return out

def project(row,ledger):
    seq=row['result']['sequence'];q=decode_request(row['request']['review']);t=seq['trigger']
    g=None if t is None else lifecycle(q,t)
    oid=row['dossier_id'];hist=ledger['event_history_by_id'].get(oid,[])
    status='no_matching_opportunity' if not hist else 'opportunity_model_conflict' if hist[0]['model']!='M3' else 'retrospective_association'
    transitions=[]
    if status=='retrospective_association':
        for e in hist:
            at=datetime.fromisoformat(e['event_at']);known=datetime.fromisoformat(e['known_at'])
            clocks={} if g is None else {k:dict(completed_by_event=g[k] is not None and datetime.fromisoformat(g[k])<=at,
                completed_by_evidence=g[k] is not None and datetime.fromisoformat(g[k])<=known)
                for k in ('formation_available_at','first_wick','first_strict_close','first_reverse_close')}
            transitions.append(dict(declared_state=e['state'],event_at=e['event_at'],known_at=e['known_at'],
                completed_bar_comparisons=clocks,reported_receipt_available=False))
    return dict(row_hash=row['row_hash'],sequence_sha256=seq['review_sha256'],review_format=seq['format'],
        instrument=row['result']['instrument'],feed_id=row['result']['feed_id'],opportunity_id=oid,
        association_status=status,association_retrospective=True,declared_transitions=transitions,
        tape_status='missing' if t is None else 'synthetic' if t['provenance']=='synthetic_test' else 'declared_observed',
        completed_minute_cut=seq.get('completed_minute_cut',seq['cut']),trigger=t,lifecycle=g,
        geometry_blockers=seq['geometry_review']['blockers'],manual_blockers=seq['manual_review']['blockers'],
        prior_declared_opportunities=seq['manual_review']['opportunities'],
        provider_authenticated=False,receipt_authenticated=False,source_trigger_selected=None,
        source_model_certified=False,execution_authorized=False)

def derive(manifest,base_dir=None):
    session_manifest={k:v for k,v in manifest.items() if k not in {"position_lifecycle","scenario_adjudications"}}
    base=run_request(session_manifest,base_dir=base_dir);slot=manifest['dossiers']['M3'];d=None
    if slot is not None:
        p=Path(slot['database'])
        if base_dir is not None and not p.is_absolute():p=Path(base_dir)/p
        with M3Store(p) as s:
            c=collect('M3',s,slot['row_hash'],datetime.fromisoformat(base['cut']))
            if c!=base['cases']['M3']:raise ValueError('M3 selection changed')
            d=project(find(s.history(),slot['row_hash']),base['budget_review']['ledger'])
    if run_request(session_manifest,base_dir=base_dir)!=base:raise ValueError('Session changed during diagnostic')
    out=dict(format='fede_august_session_m3_diagnostic/v1',parent_session_sha256=base['review_sha256'],
        cut=base['cut'],status='no_m3_dossier' if d is None else d['tape_status'],m3=d,
        independent_store_snapshots=True,atomic_cross_store_snapshot=False,
        selected_model=None,source_model_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,diagnostic_sha256=digest(out))

def export(manifest,result,dest,base_dir=None):
    if derive(manifest,base_dir)!=result:raise ValueError('Diagnostic replay mismatch')
    write_new(dest,canonical(result).encode('utf-8'));return result
