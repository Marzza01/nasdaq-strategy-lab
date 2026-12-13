"""Section 503: opt-in binding of minute IFVG observations to declared opportunity history."""
from pathlib import Path
from datetime import datetime,date,timedelta
from hashlib import sha256
import json
from fede_2026_opportunity_ledger_review import review as ledger_review,clock,bounds,ident
from fede_structure_liquidity_poi_tool import clock as minute_clock
from fede_day17_19_execution_review import ticks
from fede_august_ifvg_lifecycle502 import lifecycle,OUT as PARENT
from fede_m2_sequence416 import case
from fede_local_journal_store import digest
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_august_opportunity_geometry_section503_2026-12-13.json'
STEP=timedelta(minutes=1)

def review(*,market,bars,bindings,day,session,as_of,events,coverage,day_suitability=None):
    cut=clock(as_of);start,end=bounds(day,session)
    if set(market)!={'instrument','feed_id'} or market['instrument'] not in ('NQ','MNQ'):raise ValueError('Explicit market identity required')
    ident(market['feed_id'])
    if not isinstance(bars,list) or not bars:raise ValueError('Minute prefix required')
    origin=minute_clock(bars[0]['timestamp'])
    floor=cut.replace(second=0,microsecond=0)
    if origin>start or origin+len(bars)*STEP!=floor:raise ValueError('Exact completed minute prefix through cutoff required')
    normalized=[]
    for i,b in enumerate(bars):
        t=minute_clock(b['timestamp'])
        if t!=origin+i*STEP:raise ValueError('Noncontiguous prefix')
        o,h,l,c=(ticks(b[k]) for k in ('open','high','low','close'))
        if not l<=min(o,c)<=max(o,c)<=h:raise ValueError('Invalid OHLC')
        normalized.append(dict(timestamp=t.isoformat(),open_ticks=o,high_ticks=h,low_ticks=l,close_ticks=c))
    args=dict(day=day,session=session,events=events,coverage=coverage,day_suitability=day_suitability)
    ledger=ledger_review(as_of=cut,**args)
    history=ledger['event_history_by_id'];visible={}
    keys={'opportunity_id','model','formation','side','known_at','evidence_ref'}
    for b in bindings:
        if set(b)!=keys:raise ValueError('Exact binding shape required')
        known=clock(b['known_at'])
        if known>cut:continue
        oid=ident(b['opportunity_id'])
        if oid in visible or oid not in history or b['model']!=history[oid][0]['model']:raise ValueError('Binding identity mismatch')
        if b['model'] not in ('M1','M2'):raise ValueError('Only minute M1/M2 binding; M3 needs native 30s')
        formation=minute_clock(b['formation'])
        if not origin+2*STEP<=formation or formation+STEP>known or known<clock(datetime.fromisoformat(history[oid][0]['known_at'])):raise ValueError('Binding before evidence')
        if type(b['side']) is not int or b['side'] not in (-1,1):raise ValueError('Explicit side required')
        visible[oid]=dict(b,formation=formation,known_at=known,evidence_ref=ident(b['evidence_ref']))
    def geometry(b,t):
        t=clock(t);available=t.replace(second=0,microsecond=0)
        n=(available-origin)//STEP
        if b['formation']+STEP>available:return dict(status='formation_not_available',first_inversion_close=None,first_reverse_close=None)
        g=lifecycle(bars[:n],available,b['formation'],b['side'])
        return dict(status=g['state'],first_inversion_close=g['first_inversion_close'],
            first_reverse_close=g['first_reverse_close'],first_far_strict_wick=g['first_far_strict_wick'],
            first_reinversion_close=g['first_reinversion_close'],geometry_sha256=digest(g),
            market_geometry_id=digest(dict(market=market,gap_geometry_sha256=g['gap_geometry_sha256'])),
            completed_through=available.isoformat())
    rows=[]
    for oid,seq in sorted(history.items()):
        b=visible.get(oid);transitions=[]
        for e in seq:
            when,known=(datetime.fromisoformat(e[k]) for k in ('event_at','known_at'))
            a=geometry(b,when) if b else None
            k=geometry(b,known) if b else None
            flags=[]
            if b and b['known_at']>when:flags.append('binding_not_known_at_event')
            if b and b['known_at']>known:flags.append('binding_not_known_at_event_evidence')
            if b and e['state']=='available' and a['first_inversion_close'] is None:flags.append('strict_inversion_not_observed_at_available_event')
            if b and e['state']=='invalidated' and a['first_reverse_close'] is None:flags.append('reverse_close_not_observed_at_invalidated_event')
            earlier=('M1','M2')[:('M1','M2','M3').index(e['model'])]
            states_at_event=ledger_review(as_of=when,**args)['model_states']
            states_at_knowledge=ledger_review(as_of=known,**args)['model_states']
            transitions.append(dict(declared_state=e['state'],event_at=e['event_at'],known_at=e['known_at'],evidence_ref=e['evidence_ref'],
                geometry_at_event=a,geometry_at_knowledge=k,
                binding_known_at_event=bool(b and b['known_at']<=when),binding_known_at_knowledge=bool(b and b['known_at']<=known),
                earlier_states_at_event={m:states_at_event[m] for m in earlier},
                earlier_states_at_knowledge={m:states_at_knowledge[m] for m in earlier},diagnostic_flags=flags))
        rows.append(dict(opportunity_id=oid,model=seq[0]['model'],declared_latest_state=seq[-1]['state'],
            binding=None if b is None else dict(b,formation=b['formation'].isoformat(),known_at=b['known_at'].isoformat()),
            geometry_at_cut=geometry(b,cut) if b else None,transitions=transitions))
    out=dict(format='fede_august_opportunity_geometry/v1',market=market,cut=cut.isoformat(),
        prefix_sha256=digest(normalized),visible_ledger_sha256=digest(ledger),model_states=ledger['model_states'],
        reported_taken_ids=ledger['reported_taken_ids'],trade_already_taken=ledger['trade_already_taken'],
        covered_scopes=ledger['covered_scopes'],opportunities=rows,
        geometry_does_not_assign_states=True,source_expiry_certified=False,source_model_certified=False,
        selected_model=None,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(out,review_sha256=digest(out))

def fixtures():
    q=case('MNQ',170);day=date(2026,8,19);start,_=bounds(day,'NY_AM')
    at=lambda n:start+n*STEP
    def event(oid,m,state,n,known=None):return dict(opportunity_id=oid,model=m,state=state,event_at=at(n),known_at=at(n if known is None else known),evidence_ref='synthetic declaration')
    binding=dict(opportunity_id='b',model='M2',formation=q['selection']['trigger_bar'],side=q['side'],known_at=at(15),evidence_ref='synthetic binding')
    initial=[event('b','M2','observed',15)]
    for name,events,bs,cv in [
        ('no_declarations',[],[],[]),
        ('observed',initial,[binding],[]),
        ('available_before_close',initial+[event('b','M2','available',16)],[binding],[]),
        ('available_at_close',initial+[event('b','M2','available',17)],[binding],[]),
        ('rejected',initial+[event('b','M2','rejected',16)],[binding],[]),
        ('missed',initial+[event('b','M2','available',17),event('b','M2','missed',18)],[binding],[]),
        ('invalidated',initial+[event('b','M2','available',17),event('b','M2','invalidated',18)],[binding],[]),
        ('taken',initial+[event('b','M2','available',17),event('b','M2','taken',18)],[binding],[]),
        ('late_binding',initial+[event('b','M2','available',17)],[dict(binding,known_at=at(19))],[]),
        ('prior_missed_late', [event('a','M1','observed',1),event('a','M1','available',2),event('a','M1','missed',3,19)]+initial+[event('b','M2','available',17)],[binding],[]),
        ('explicit_prior_coverage',initial+[event('b','M2','available',17)],[binding],[dict(scope='M1',start=start,end=at(n),known_at=at(n),evidence_ref='synthetic complete review') for n in (15,17,20)]),
        ('unbound_m3', [event('c','M3','observed',18)],[],[])]:
        yield name,dict(market=dict(instrument='MNQ',feed_id='exposed_minute_sample'),bars=q['bars'],bindings=bs,
            day=day,session='NY_AM',as_of=at(20),events=events,coverage=cv)

def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=502:raise ValueError('Parent changed')
    cases=[dict(name=name,review=review(**q)) for name,q in fixtures()]
    return dict(section=503,parent_sha256=sha256(PARENT.read_bytes()).hexdigest(),synthetic_declarations=True,scenarios=cases,
        summary=dict(scenarios=len(cases),flagged_transitions=sum(bool(t['diagnostic_flags']) for c in cases for o in c['review']['opportunities'] for t in o['transitions'])),
        limitations=['Actual exposed MNQ minute archive; all opportunity declarations and binding times are synthetic, not source adjudications.',
          'Explicit market identity is caller supplied, not authenticated; geometry at event or knowledge is retrospective unless binding known at that instant.',
          'Only M1/M2 minute geometry binding supported; M3 remains unbound, not reconstructed from minutes.',
          'No source rule that invalidation requires reverse close; diagnostics only. No automatic opportunity, execution, budget or expiry inference.'],
        source_model_certified=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
    print(r['summary'],flush=True)
