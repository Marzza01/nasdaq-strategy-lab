"""Section 495: opt-in event linkage audit, no change to archived management engines."""
import json
from pathlib import Path
from collections import defaultdict
from fede_october_bound_management412 import review as bound_review, geometry, clock
from fede_october_management_lot_reconciliation494 import review as lot_review, OUT as PARENT
from fede_2026_bound_context_review import digest

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_october_management_reference_audit_section495_2026-12-13.json'

def audit(q):
    base=bound_review(q)
    m=q['management']; tape=q['tape']; side=m['side']
    ledger=lot_review(m)
    if ledger['legacy_review_sha256']!=base['accounting']['review_sha256']:
        raise ValueError('Accounting identity mismatch')
    bindings=base['bindings']; confirmations={}; uses=defaultdict(list); actions=[]
    for e in m['events']:
        kind=e['kind']; eid=e['id']
        if kind=='confirmation':
            confirmations[eid]=e
            continue
        if kind not in ('entry','stop') or e['confirmation_id'] is None:continue
        cid=e['confirmation_id']; c=confirmations[cid]; z=bindings[cid]
        sel=q['confirmations'][cid]; at=clock(e['at'])
        flags=[]; prev=list(uses[z['reference_id']])
        # Report exact reference reuse, including aliases with distinct event IDs.
        if kind=='entry' and any(x['kind']=='entry' for x in prev):
            flags.append('reference_reused_for_addition')
        if kind=='stop' and any(x['kind']=='stop' for x in prev):
            flags.append('reference_reused_for_stop')
        if sel['kind'] in ('support_fvg','structure_close','protected_reference'):
            try:
                current=geometry(tape,at,side,sel)
                if current['reference_id']!=z['reference_id']:
                    status='reference_identity_changed'
                    flags.append(status)
                else:status='geometry_reproduced_at_action'
            except ValueError:
                status='geometry_not_reproduced_at_action'
                flags.append(status)
        else:
            # The IFVG comparator has no source-certified expiry rule.
            status='historical_confirmation_only'
        stop_link=None
        if kind=='stop':
            s=q['stops'][eid]; dest=bindings[eid]
            same_selection=({k:v for k,v in sel.items() if k!='kind'}==
                            {k:v for k,v in s.items() if k!='kind'})
            structural=sel['kind'] in ('structure_close','protected_reference')
            same_prefix=z['observed_prefix_sha256']==dest['observed_prefix_sha256']
            same_observed=z['observed_at']==dest['observed_at']
            same=structural and same_selection and same_prefix and same_observed
            stop_link=dict(same_structural_selection=bool(same),same_reference_id=z['reference_id']==dest['reference_id'],
                stop_reference_observed_at=dest['observed_at'],
                stop_reference_observed_after_confirmation_event=clock(dest['observed_at'])>clock(c['at']))
            if not same:flags.append('confirmation_not_bound_to_same_structural_selection')
            if stop_link['stop_reference_observed_after_confirmation_event']:flags.append('stop_reference_observed_after_confirmation')
        uses[z['reference_id']].append(dict(event_id=eid,kind=kind,confirmation_id=cid))
        actions.append(dict(event_id=eid,kind=kind,confirmation_id=cid,confirmation_reference_id=z['reference_id'],
            confirmation_observed_at=z['observed_at'],confirmation_known_at=c['known_at'],action_at=e['at'],
            earlier_reference_uses=prev,reference_status=status,stop_link=stop_link,diagnostic_flags=flags))
    result=dict(format='fede_october_management_reference_audit/v1',input_sha256=digest(q),
        bound_review_sha256=base['review_sha256'],lot_review_sha256=ledger['review_sha256'],
        actions=actions,flagged_actions=sum(bool(a['diagnostic_flags']) for a in actions),
        accounting=dict(legacy_peak_usd_exact=ledger['legacy_peak_usd_exact'],lot_peak_usd_exact=ledger['lot_peak_usd_exact'],
            legacy_within_trade_budget=ledger['legacy_within_trade_budget'],lot_within_trade_budget=ledger['lot_within_trade_budget']),
        diagnostic_only=True,source_confirmation_expiry_certified=False,source_selector_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def fixtures():
    # Reuse the existing synthetic bridge fixture, never real market data.
    from test_fede_october_bound_management412 import packet, stamp, START
    from datetime import timedelta
    def ev(i,k,**kw):
        return dict(id=str(i),kind=k,at=stamp(i),known_at=stamp(i),evidence_ref='synthetic',**kw)
    def protected(q):
        s=dict(kind='protected_reference',cadence_seconds=15,break_pivot_bar=stamp(45),protected_pivot_bar=stamp(120),width=1)
        z=geometry(q['tape'],START+timedelta(seconds=226),1,s)
        return s,z
    q=packet()
    yield 'baseline',q
    q=packet();s,z=protected(q)
    q['management']['events'] += [ev(226,'confirmation',basis='protected_reference',reference_id=z['reference_id']),
        ev(227,'stop',stop_ticks=89,protected_reference=z['reference_id'],confirmation_id='226')]
    q['confirmations']['226']=s;q['stops']['227']=s
    yield 'matching_stop',q
    q=packet();s,z=protected(q)
    q['management']['events'] += [ev(227,'stop',stop_ticks=89,protected_reference=z['reference_id'],confirmation_id='181')]
    q['stops']['227']=s
    yield 'unrelated_stop_confirmation',q
    q=packet();c=q['management']['events'][1]
    q['management']['events'] += [ev(183,'confirmation',basis=c['basis'],reference_id=c['reference_id']),
        ev(184,'entry',price_ticks=115,contracts=1,fee_usd=1,confirmation_id='183')]
    q['confirmations']['183']=dict(q['confirmations']['181'])
    yield 'aliased_addition',q
    q=packet();s,z=protected(q)
    q['tape']['bars'].extend([dict(timestamp=stamp(240),open_ticks=124,high_ticks=125,low_ticks=89,close_ticks=100),
        dict(timestamp=stamp(255),open_ticks=100,high_ticks=110,low_ticks=95,close_ticks=105)])
    q['tape']['cut']=q['management']['cut']=stamp(270)
    q['management']['events'] += [ev(226,'confirmation',basis='protected_reference',reference_id=z['reference_id']),
        ev(256,'entry',price_ticks=100,contracts=1,fee_usd=1,confirmation_id='226')]
    q['confirmations']['226']=s
    yield 'crossed_protected_reference',q

def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=494:raise ValueError('Parent changed')
    cases=[dict(name=name,review=audit(q)) for name,q in fixtures()]
    return dict(section=495,parent_sha256=digest(p),scenarios=cases,
        summary=dict(scenarios=len(cases),flagged_scenarios=sum(bool(c['review']['flagged_actions']) for c in cases),
            flagged_actions=sum(c['review']['flagged_actions'] for c in cases)),
        limitations=['Synthetic declared 15s tape only; no exchange authentication or fills.',
            'Reference reuse, geometry refresh and same-structural-selection linkage are diagnostic engineering comparisons, not mandatory source rules.',
            'IFVG confirmation expiry remains unresolved; historical observation is not proof of current validity.',
            'Only complete bars by action time; partial bar ordering unresolved. Existing section411/412/494 outputs preserved.'],
        trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(r['summary'])
    for c in r['scenarios']:print(c['name'],[(x['event_id'],x['reference_status'],x['diagnostic_flags']) for x in c['review']['actions']],flush=True)
