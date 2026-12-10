"""Conservative research-only budget reconciliation around the opportunity ledger.

Trade-level reports, not order or fill records. The supplied plan and coverage
are unverified reviewer assertions. NY civil date is an engineering grouping.
"""
from datetime import datetime, time
from fede_2026_opportunity_ledger_review import bounds, clock, ident, review

MODES = ('one_daily', 'one_each_session')
SESSIONS = ('NY_AM', 'ASIA_PM')


def review_budget(*, day, session, as_of, events, coverage, day_suitability=None,
                  budget_plan=None, execution_reports=None, prior_execution_coverage=None):
    """Retain all ledger blockers, distinguish session and daily trade budget.

    execution_reports are independent trade-level assertions with stable trade_id,
    optional opportunity_id, event_at, known_at, evidence_ref. Same-ID reports are
    rejected; partial fills must be reconciled by the caller. Never infer an
    execution from a setup, or a unique trade count across heterogeneous claims.
    prior_execution_coverage must explicitly cover midnight to session start
    to infer absence of earlier trades for the one-daily engineering grouping.
    """
    ledger = review(day=day, session=session, as_of=as_of, events=events,
                    coverage=coverage, day_suitability=day_suitability)
    cut = clock(as_of)
    start, end = bounds(day, session)
    from fede_2026_opportunity_ledger_review import NY
    midnight = clock(datetime.combine(day, time(0), NY))
    blockers = list(ledger['blockers'])
    mode = None
    plan_evidence = None
    if budget_plan is not None:
        if not isinstance(budget_plan, dict) or set(budget_plan) != {'value','known_at','evidence_ref'}:
            raise ValueError('Invalid budget plan assertion')
        known = clock(budget_plan['known_at'])
        if known <= cut:
            if budget_plan['value'] not in MODES:
                raise ValueError('Unknown budget plan')
            mode = budget_plan['value']
            plan_evidence = {'known_at': known.isoformat(), 'evidence_ref': ident(budget_plan['evidence_ref'])}
            if known > start:
                blockers.append('budget_plan_not_known_at_session_start')
    if mode is None:
        blockers.append('budget_plan_unresolved')
    prior_complete = False
    prior_provenance = None
    if prior_execution_coverage is not None:
        c = prior_execution_coverage
        if not isinstance(c, dict) or set(c) != {'start','end','known_at','evidence_ref'}:
            raise ValueError('Invalid prior execution coverage')
        known = clock(c['known_at'])
        if known <= cut:
            a, b = clock(c['start']), clock(c['end'])
            if not midnight <= a <= b <= start or b > known:
                raise ValueError('Invalid prior execution coverage chronology')
            prior_provenance = {'start': a.isoformat(), 'end': b.isoformat(),
                                'known_at': known.isoformat(), 'evidence_ref': ident(c['evidence_ref'])}
            prior_complete = a == midnight and b == start
    reports = []
    ids = set()
    if execution_reports is None:
        execution_reports = []
    if not isinstance(execution_reports, list):
        raise ValueError('Execution report list required')
    keys = {'trade_id','opportunity_id','event_at','known_at','evidence_ref'}
    for r in execution_reports:
        if not isinstance(r, dict) or set(r) != keys:
            raise ValueError('Invalid execution report shape')
        known = clock(r['known_at'])
        if known > cut:
            continue
        when = clock(r['event_at'])
        if not midnight <= when <= known:
            raise ValueError('Execution outside NY civil day or evidence precedes event')
        tid = ident(r['trade_id'])
        if tid in ids:
            raise ValueError('Duplicate trade-level report ID; reconcile fills externally')
        ids.add(tid)
        oid = None if r['opportunity_id'] is None else ident(r['opportunity_id'])
        source_session = next((name for name in SESSIONS
                               if bounds(day,name)[0] <= when < bounds(day,name)[1]),None)
        reports.append({'trade_id':tid,'opportunity_id':oid,'event_at':when.isoformat(),
                        'known_at':known.isoformat(),'evidence_ref':ident(r['evidence_ref']),
                        'source_window':source_session,
                        'period':'prior' if when < start else 'current',
                        'retrospective':known > when})
    reports.sort(key=lambda r: (r['event_at'],r['trade_id']))
    current = [r for r in reports if r['period']=='current']
    prior = [r for r in reports if r['period']=='prior']
    history = ledger['event_history_by_id']
    matched = []
    unlinked = []
    inconsistent = []
    links = {}
    for r in current:
        oid = r['opportunity_id']
        if oid is None:
            unlinked.append(r['trade_id'])
            continue
        links.setdefault(oid,[]).append(r['trade_id'])
        seq = history.get(oid, [])
        if seq and seq[-1]['state']=='taken' and seq[-1]['event_at']==r['event_at']:
            matched.append(r['trade_id'])
        else:
            inconsistent.append(r['trade_id'])
    if unlinked:
        blockers.append('current_execution_without_model_identity')
    if inconsistent:
        blockers.append('execution_report_without_matching_taken_event')
    if any(len(v)>1 for v in links.values()):
        blockers.append('multiple_reports_linked_to_same_opportunity')
    if any(r['source_window'] is None for r in reports):
        blockers.append('reported_execution_outside_source_windows')
    if any(r['retrospective'] for r in reports):
        blockers.append('retrospective_execution_evidence_present')
    if len(current)>1:
        blockers.append('multiple_current_trade_level_reports')
    if len(prior)>1:
        blockers.append('multiple_prior_trade_level_reports')
    # Do not sum reports and opportunity claims: identity may be ambiguous.
    claims = ledger['reported_taken_ids']
    if claims and any(r['trade_id'] not in matched for r in current):
        blockers.append('cross_record_trade_identity_unresolved')
    session_taken = True if current else ledger['trade_already_taken']
    if session_taken is True:
        blockers = [b for b in blockers if b!='execution_history_incomplete']
        blockers.append('reported_session_budget_consumed')
    prior_taken = True if prior else False if prior_complete else None
    day_taken = True if session_taken is True or prior_taken is True else False if session_taken is False and prior_taken is False else None
    if session_taken is True or mode=='one_daily' and prior_taken is True:
        status = 'consumed_reported'
    elif mode=='one_daily' and (session_taken is None or prior_taken is None):
        status = 'unresolved'
        if prior_taken is None:
            blockers.append('prior_daily_execution_history_incomplete')
    elif mode in MODES and session_taken is False:
        status = 'not_consumed_reported'
    else:
        status = 'unresolved'
    if status=='consumed_reported':
        blockers.append('applicable_budget_consumed_reported')
    elif status=='unresolved':
        blockers.append('applicable_budget_unresolved')
    return {'ledger':ledger,'budget_mode':mode,'budget_plan_evidence':plan_evidence,
            'day_grouping':'NY_civil_date_engineering_convention',
            'prior_coverage_complete_reported':prior_complete,'prior_coverage_evidence':prior_provenance,
            'execution_reports':reports,'matched_current_report_ids':matched,
            'unlinked_current_report_ids':unlinked,'inconsistent_current_report_ids':inconsistent,
            'reported_opportunity_taken_ids':claims,'unique_actual_trade_count':None,
            'session_trade_taken':session_taken,'earlier_day_trade_taken':prior_taken,
            'day_trade_taken':day_taken,'applicable_budget_status':status,
            'blockers':list(dict.fromkeys(blockers)),
            'review_scope_only':True,'cross_session_budget_authenticated':False,
            'source_order_records_authenticated':False,'execution_authorized':False,
            'trade_signal':False,'backtest_trade':False,'live_order':False}
