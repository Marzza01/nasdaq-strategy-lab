"""Research-only chronological opportunity evidence; not a trading gate.

All assertions are supplied by a reviewer. No OHLC-based selection or orders.
The caller may pass explicit snapshots to the existing manual review contract.
"""
from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo('America/New_York')
MODELS = ('M1', 'M2', 'M3')
STATES = ('observed', 'available', 'rejected', 'missed', 'taken', 'invalidated')
TRANSITIONS = {None: {'observed'}, 'observed': {'available', 'rejected'},
               'available': {'missed', 'taken', 'invalidated'}}


def clock(x):
    if not isinstance(x, datetime) or x.utcoffset() is None:
        raise ValueError('Aware datetime required')
    return x.astimezone(timezone.utc)


def ident(x):
    if not isinstance(x, str) or not x.strip() or x.strip() != x:
        raise ValueError('Canonical nonblank identifier required')
    return x


def evidence(x):
    return ident(x)


def bounds(day, session):
    if type(day) is not date or session not in ('NY_AM', 'ASIA_PM'):
        raise ValueError('Explicit NY civil date and source session required')
    start, end = (time(9, 30), time(11)) if session == 'NY_AM' else (time(20), time(21, 30))
    return tuple(clock(datetime.combine(day, t, NY)) for t in (start, end))


def review(*, day, session, as_of, events, coverage, day_suitability=None):
    """Review an immutable event list as of a cutoff within the source window.

    Each event: opportunity_id/model/state/event_at/known_at/evidence_ref.
    Coverage assertions: model or 'execution', start/end/known_at/evidence_ref.
    Coverage is an explicit caller assertion of complete review, not inferred
    from event absence. Only full, contemporaneously available coverage counts.
    No cross-session daily budget is inferred. Taken means a reported actual
    execution, not a pending order or a hypothetical drawing.
    """
    start, end = bounds(day, session)
    cut = clock(as_of)
    if not start <= cut <= end:
        raise ValueError('Cutoff outside source window')
    if not isinstance(events, list) or not isinstance(coverage, list):
        raise ValueError('Event and coverage lists required')
    visible = []
    event_keys = {'opportunity_id','model','state','event_at','known_at','evidence_ref'}
    for e in events:
        if not isinstance(e, dict) or set(e) != event_keys:
            raise ValueError('Invalid event shape')
        known = clock(e['known_at'])
        # Do not validate unseen event content or let it influence a snapshot.
        if known > cut:
            continue
        when = clock(e['event_at'])
        if not start <= when <= known or when >= end:
            raise ValueError('Event outside window or evidence precedes event')
        if e['model'] not in MODELS or e['state'] not in STATES:
            raise ValueError('Invalid model or state')
        visible.append((when, known, ident(e['opportunity_id']), e['model'], e['state'], evidence(e['evidence_ref'])))
    visible.sort(key=lambda x: (x[0], x[1], x[2]))
    history = {}
    for when, known, oid, model, state, ref in visible:
        seq = history.setdefault(oid, [])
        prev = seq[-1] if seq else None
        if prev and (prev['model'] != model or when <= prev['event_at'] or known < prev['known_at']):
            raise ValueError('Conflicting identity or chronology; same-clock transitions unresolved')
        if state not in TRANSITIONS.get(prev['state'] if prev else None, set()):
            raise ValueError('Invalid opportunity transition')
        seq.append(dict(model=model,state=state,event_at=when,known_at=known,evidence_ref=ref))
    covered = set()
    coverage_evidence = {}
    coverage_assertions = []
    for c in coverage:
        if not isinstance(c, dict) or set(c) != {'scope','start','end','known_at','evidence_ref'}:
            raise ValueError('Invalid coverage assertion')
        known = clock(c['known_at'])
        if known > cut:
            continue
        a,b = clock(c['start']),clock(c['end'])
        if c['scope'] not in (*MODELS,'execution') or not start <= a <= b <= known or b > cut:
            raise ValueError('Invalid coverage chronology or scope')
        ref = evidence(c['evidence_ref'])
        complete = a == start and b == cut
        coverage_assertions.append({'scope':c['scope'], 'start':a.isoformat(),
            'end':b.isoformat(), 'known_at':known.isoformat(), 'evidence_ref':ref,
            'complete_through_cutoff':complete})
        if complete:
            covered.add(c['scope'])
            coverage_evidence.setdefault(c['scope'], []).append(ref)
    coverage_assertions.sort(key=lambda r: (r['scope'],r['start'],r['end'],r['known_at'],r['evidence_ref']))
    for refs in coverage_evidence.values():
        refs.sort()
    outcomes = {m: [] for m in MODELS}
    for oid, seq in history.items():
        outcomes[seq[-1]['model']].append((oid, seq[-1]['state']))
    taken = sorted(oid for oid, seq in history.items() if seq[-1]['state']=='taken')
    trade_taken = True if taken else False if 'execution' in covered else None
    blockers = []
    if len(taken) > 1:
        blockers.append('multiple_reported_executions_in_session')
    if trade_taken is True:
        blockers.append('reported_session_budget_consumed')
    elif trade_taken is None:
        blockers.append('execution_history_incomplete')
    model_states = {}
    for m, entries in outcomes.items():
        states = {v for _,v in entries}
        # Preserve any active or missed setups even when history is incomplete.
        # Do not turn them into eligible snapshot inputs without full coverage.
        if m not in covered or states & {'observed', 'taken', 'invalidated'}:
            value = 'unresolved'
        elif 'available' in states:
            value = 'available'
            if 'missed' in states:
                blockers.append(m+'_earlier_missed_alongside_available')
            if sum(v == 'available' for _,v in entries) > 1:
                blockers.append(m+'_multiple_available_opportunities')
        elif 'missed' in states:
            value = 'missed'
        else:
            value = 'no_entry'  # only explicit complete review plus no active or missed setup
        model_states[m] = value
    suitability = None
    suitability_evidence = None
    if day_suitability is not None:
        if not isinstance(day_suitability,dict) or set(day_suitability) != {'value','known_at','evidence_ref'}:
            raise ValueError('Invalid suitability assertion')
        if clock(day_suitability['known_at']) <= cut:
            if type(day_suitability['value']) is not bool:
                raise ValueError('Explicit suitability boolean required')
            ref = evidence(day_suitability['evidence_ref'])
            suitability = day_suitability['value']
            suitability_evidence = {'value':suitability,'known_at':clock(day_suitability['known_at']).isoformat(), 'evidence_ref':ref}
    if suitability is not True:
        blockers.append('day_suitability_unresolved' if suitability is None else 'unsuitable_day_reported')
    if any(v=='unresolved' for v in model_states.values()):
        blockers.append('opportunity_history_unresolved')
    if any(v=='missed' for v in model_states.values()):
        blockers.append('missed_opportunity_eligibility_unresolved')
    if sum(v=='available' for v in model_states.values())>1:
        blockers.append('simultaneous_availability_requires_adjudication')
    if cut == end:
        blockers.append('outside_half_open_operating_window')
    # Retrospective evidence is not contemporaneous choice evidence.
    late = sorted(oid for oid, seq in history.items() if any(x['event_at'] < x['known_at'] for x in seq))
    if late:
        blockers.append('retrospective_event_evidence_present')
    return {'session':session,'ny_civil_date':day.isoformat(),'as_of':cut.isoformat(),
            'model_states':model_states,'opportunity_states_by_model':outcomes,
            'event_history_by_id':{oid:[{**x,'event_at':x['event_at'].isoformat(),'known_at':x['known_at'].isoformat()} for x in seq] for oid,seq in history.items()},
            'covered_scopes':sorted(covered),'coverage_evidence':coverage_evidence,
            'coverage_assertions':coverage_assertions,'day_suitability_evidence':suitability_evidence,
            'reported_taken_ids':taken,'trade_already_taken':trade_taken,
            'day_conditions_good':suitability,'retrospective_ids':late,'blockers':blockers,
            'source_tie_rule_confirmed':False,'source_missed_fallback_confirmed':False,
            'source_execution_authenticated':False,'cross_session_budget_verified':False,
            'selected_model':None,'execution_authorized':False,'trade_signal':False,
            'backtest_trade':False,'live_order':False}
