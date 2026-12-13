"""Section 505: observer-receipt-aware M1 session diagnostic, no source selection."""
from datetime import datetime,timedelta
from pathlib import Path
from fede_august_session_review422 import run_request,collect,find
from fede_m1_review_workflow import open_pair,read_packet
from fede_m1_evidence_store import restore
from fede_live_observer_store import strict_json
from fede_2026_model_review_contract import bound_minute_prefix,m1_ifvg_chronology
from fede_2026_opportunity_ledger_review import clock
from fede_august_ifvg_lifecycle502 import lifecycle
from fede_local_journal_store import digest,canonical
from fede_local_journal_backup import write_new

def receipt_at(rows,completed_at,recoveries=()):
    if completed_at is None:return None
    t=clock(datetime.fromisoformat(completed_at))
    start=clock(datetime.fromisoformat(rows[0]['start']))
    step=timedelta(seconds=30)
    delta=t-start
    if delta%step or not step<=delta<=len(rows)*step:raise ValueError('Observation outside receipt prefix')
    n=delta//step
    receipts=[clock(datetime.fromisoformat(r['received_at'])) for r in rows[:n]]
    # Full contiguous prefix required; never treat the bar-end clock as receipt.
    receipts.extend(clock(datetime.fromisoformat(r['observed_at'])) for r in recoveries if r['recovered_bars']>0 and r['first_seq']<=n)
    return max(receipts).isoformat()

def project(store,row,ledger):
    result=row['result'];raw=restore(row['input']);ident=result['identity']
    seq=raw['observer_seq'];oid=ident['record_id']
    with store.transaction():
        anchor=store.observer.db.execute('SELECT output,row_hash FROM observer_events WHERE seq=?',(seq,)).fetchone()
        if anchor is None or anchor[1]!=raw['observer_row_hash']:raise ValueError('Observer anchor mismatch')
        output=strict_json(anchor[0]);rows=store.observer.observer.rows[:seq]
        if output['payload_sha256']!=ident['observer_payload_sha256']:raise ValueError('Payload identity mismatch')
        p=output['payload'];cut=clock(datetime.fromisoformat(p['cut']))
        matches=[(o,c) for o in p['observations'] if o['cadence']==60 for c in o['candidate_geometry'] if c['record_id']==oid]
        if len(matches)!=1:raise ValueError('Candidate identity mismatch')
        obs,c=matches[0];minute=bound_minute_prefix(p,rows,obs['completed_bars'])
        ch=m1_ifvg_chronology(bars=minute,cut=cut,candidate=c)
        if ch!=result['sections']['core']['ifvg_chronology']:raise ValueError('Chronology identity mismatch')
        formation=minute[c['identity']['gap_index']].start
        bars=[dict(timestamp=b.start,open=b.open,high=b.high,low=b.low,close=b.close) for b in minute]
        life=lifecycle(bars,cut,formation,c['identity']['side'])
        if life['first_inversion_close']!=ch['first_strict_close_observed_at']:raise ValueError('Lifecycle identity mismatch')
        recoveries=[r['payload'] for r in store.observer._recovery_history() if r['payload']['first_seq']<=seq and r['payload']['recovered_bars']>0]
        clocks={k:dict(completed_at=ch[k],reported_prefix_received_at=receipt_at(rows,ch[k]),recovery_adjusted_available_at=receipt_at(rows,ch[k],recoveries)) for k in
                ('formation_available_at','first_wick_observed_at','first_strict_close_observed_at')}
        receipt=p['received_at']
        if receipt_at(rows,p['cut'])!=receipt:raise ValueError('Receipt anchor mismatch')
    hist=ledger['event_history_by_id'].get(oid,[])
    status='no_matching_opportunity' if not hist else 'opportunity_model_conflict' if hist[0]['model']!='M1' else 'retrospective_association'
    transitions=[]
    if status=='retrospective_association':
        for e in hist:
            when,known=(clock(datetime.fromisoformat(e[k])) for k in ('event_at','known_at'))
            visible={k:dict(completed_by_event=v['completed_at'] is not None and clock(datetime.fromisoformat(v['completed_at']))<=when,
                receipt_by_event=v['recovery_adjusted_available_at'] is not None and clock(datetime.fromisoformat(v['recovery_adjusted_available_at']))<=when,
                receipt_by_evidence=v['recovery_adjusted_available_at'] is not None and clock(datetime.fromisoformat(v['recovery_adjusted_available_at']))<=known)
                for k,v in clocks.items()}
            transitions.append(dict(declared_state=e['state'],event_at=e['event_at'],known_at=e['known_at'],
                observations=visible,anchor_received_by_event=clock(datetime.fromisoformat(receipt))<=when,
                anchor_received_by_evidence=clock(datetime.fromisoformat(receipt))<=known))
    return dict(row_hash=row['row_hash'],review_sha256=result['review_sha256'],observer_row_hash=raw['observer_row_hash'],
        observer_payload_sha256=output['payload_sha256'],observer_prefix_sha256=p['prefix_sha256'],
        observer_contract=store.observer.observer.config['contract'],observer_feed_id=store.observer.observer.config['feed_id'],
        input_kind=p['input_kind'],record_id=oid,cut=p['cut'],reported_anchor_received_at=receipt,
        receipt_delay_seconds=p['receipt_delay_seconds'],recovered_prefix_ranges=[dict(first_seq=r['first_seq'],last_seq=r['last_seq'],observed_at=r['observed_at']) for r in recoveries],clocks=clocks,lifecycle=life,association_status=status,
        declared_transitions=transitions,association_retrospective=True,receipt_authenticated=False,source_trigger_selected=None)

def derive(manifest,base_dir=None):
    session_manifest={k:v for k,v in manifest.items() if k not in {"position_lifecycle","scenario_adjudications"}}
    base=run_request(session_manifest,base_dir=base_dir);slot=manifest['dossiers']['M1'];d=None
    def local(v):
        p=Path(v)
        return p if base_dir is None or p.is_absolute() else Path(base_dir)/p
    if slot is not None:
        cut=clock(datetime.fromisoformat(base['cut']))
        with open_pair(local(slot['observer']),local(slot['evidence']),read_packet(local(slot['config']))) as s:
            c=collect('M1',s,slot['row_hash'],cut)
            if c!=base['cases']['M1']:raise ValueError('M1 selection changed')
            r=find(s.history(),slot['row_hash'])
            d=project(s,r,base['budget_review']['ledger'])
    if run_request(session_manifest,base_dir=base_dir)!=base:raise ValueError('Session changed during diagnostic')
    out=dict(format='fede_august_session_m1_receipt_diagnostic/v1',parent_session_sha256=base['review_sha256'],
        cut=base['cut'],status='no_m1_dossier' if d is None else d['association_status'],m1=d,
        independent_store_snapshots=True,atomic_cross_store_snapshot=False,source_model_certified=False,
        selected_model=None,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,diagnostic_sha256=digest(out))
def export(manifest,result,dest,base_dir=None):
    if derive(manifest,base_dir)!=result:raise ValueError('Diagnostic replay mismatch')
    write_new(dest,canonical(result).encode('utf-8'));return result
