"""Adapter for the existing manual review contract; never an execution gate.

Default dependency is the repository's fede_2026_model_review_contract.review.
A supplied callable enables isolated interface tests, not repository integration.
"""
import hashlib
import json
from fede_2026_opportunity_ledger_review import clock
from fede_2026_session_budget_review import review_budget


def review_with_contract(*, ledger_inputs, conditions, trigger_seconds, trigger_coverage,
                         same_clock_selection=None, contract=None):
    budget = review_budget(**ledger_inputs)
    blockers = list(budget['blockers'])
    result = {'budget_review':budget, 'contract_review':None,
              'candidate_for_manual_review':None,'blockers':blockers,
              'status':'abstain_or_review','execution_authorized':False,
              'trade_signal':False,'backtest_trade':False,'live_order':False}
    # All ledger/budget blockers must survive. Never pass a degraded snapshot.
    if blockers:
        return result
    if contract is None:
        from fede_2026_model_review_contract import review as contract
    cutoff = clock(ledger_inputs['as_of'])
    digest = hashlib.sha256(json.dumps(budget,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    def assertion(v):
        return None if v is None else {'value':v,'available_at':cutoff,'evidence_ref':'derived_reviewer_snapshot_sha256:'+digest}
    ledger = budget['ledger']
    snapshot = contract(decision=cutoff,
        opportunities={m:assertion(v) for m,v in ledger['model_states'].items()},
        trade_taken=assertion(budget['session_trade_taken']),
        day_suitable=assertion(ledger['day_conditions_good']),conditions=conditions,
        trigger_seconds=trigger_seconds,coverage=trigger_coverage,
        same_clock_selection=same_clock_selection)
    if not isinstance(snapshot,dict) or any(snapshot.get(k) is not False for k in ('execution_authorized','trade_signal','backtest_trade','live_order')):
        raise ValueError('Manual contract must explicitly prohibit execution and signals')
    reasons = snapshot.get('blockers')
    if not isinstance(reasons,list) or any(not isinstance(b,str) for b in reasons):
        raise ValueError('Invalid contract blockers')
    result['contract_review'] = snapshot
    result['blockers'].extend('contract:'+b for b in reasons)
    if snapshot.get('status')=='manual_case_review_ready' and not reasons:
        candidate = snapshot.get('candidate_for_review')
        active = [m for m,v in ledger['model_states'].items() if v=='available']
        if active != [candidate]:
            result['blockers'].append('contract_candidate_conflicts_with_ledger')
        else:
            result['status']='manual_case_review_ready'
            result['candidate_for_manual_review']=candidate
    elif not reasons:
        result['blockers'].append('contract_not_ready')
    return result
