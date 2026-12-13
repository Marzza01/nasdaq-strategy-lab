"""Section 494: opt-in FIFO lot-loss and cost reconciliation; v1 unchanged."""
from fractions import Fraction
from pathlib import Path
import json
from fede_october_management411 import review as legacy_review, amount
from fede_2026_bound_context_review import digest
from fede_october_trailing_support493 import OUT as PARENT
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_october_management_lot_reconciliation_section494_2026-12-13.json'

def review(q):
    """Supplied events only. Two distinct conservative accounting policies."""
    base=legacy_review(q)
    p=q['plan']; side=q['side']; ef=amount(p['exit_fee_per_contract_usd']); slip=p['slippage_ticks']
    cap=amount(p['trade_budget_usd']); daily=amount(p['daily_budget_usd']); prior=amount(p['prior_daily_loss_usd'])
    lots=[]; rows=[]; gross=allocated=exit_fees=paid=lot_losses=lot_gains=peak=Fraction(0)
    stop=p['initial_stop_ticks']
    for e,old in zip(q['events'],base['timeline'],strict=True):
        k=e['kind']; pieces=[]
        if k=='entry':
            fee=amount(e['fee_usd']); paid+=fee
            lots.append(dict(id=e['id'],price=e['price_ticks'],remaining=e['contracts'],entry_fee_each=fee/e['contracts']))
        elif k=='stop':stop=e['stop_ticks']
        elif k=='exit':
            fee=amount(e['fee_usd']); paid+=fee; per=fee/e['contracts']; remaining=e['contracts']
            for lot in lots:
                n=min(remaining,lot['remaining'])
                if not n:continue
                g=Fraction(side*(e['price_ticks']-lot['price'])*n,2)
                a=lot['entry_fee_each']*n; f=per*n; net=g-a-f
                gross+=g; allocated+=a; exit_fees+=f
                lot_losses+=max(Fraction(0),-net); lot_gains+=max(Fraction(0),net)
                lot['remaining']-=n; remaining-=n
                pieces.append(dict(entry_event_id=lot['id'],contracts=n,gross_usd_exact=str(g),
                    allocated_entry_fee_usd_exact=str(a),allocated_exit_fee_usd_exact=str(f),net_usd_exact=str(net)))
                if not remaining:break
            if remaining:raise ValueError('Unmatched exit')
        n=sum(l['remaining'] for l in lots)
        unallocated=sum((l['entry_fee_each']*l['remaining'] for l in lots),Fraction(0))
        signed_open=conservative=Fraction(0)
        for lot in lots:
            per=Fraction(side*(lot['price']-stop)+slip,2)+ef+lot['entry_fee_each']
            signed_open+=per*lot['remaining'];conservative+=max(Fraction(0),per)*lot['remaining']
        realized=gross-allocated-exit_fees
        if paid!=allocated+exit_fees+unallocated or realized!=lot_gains-lot_losses:raise ValueError('Ledger invariant failed')
        if (n!=old['remaining'] or realized!=Fraction(old['realized_net_usd_exact']) or signed_open!=Fraction(old['open_stop_cost_usd_exact'])):raise ValueError('Legacy accounting parity failed')
        weighted=str(Fraction(sum(l['price']*l['remaining'] for l in lots),n)) if n else None
        if weighted!=old['weighted_entry_ticks_exact']:raise ValueError('Average parity failed')
        old_exposure=Fraction(old['conservative_exposure_usd_exact'])
        old_losses=Fraction(old['realized_loss_without_profit_credits_usd_exact'])
        if old_exposure!=old_losses+conservative or lot_losses<old_losses:raise ValueError('Loss policy invariant failed')
        exposure=lot_losses+conservative;peak=max(peak,exposure)
        rows.append(dict(event_id=e['id'],kind=k,remaining=n,weighted_entry_ticks_exact=weighted,
            exit_fifo_pieces=pieces,realized_net_usd_exact=str(realized),realized_gains_by_lot_usd_exact=str(lot_gains),
            realized_losses_by_lot_usd_exact=str(lot_losses),realized_losses_by_exit_event_usd_exact=str(old_losses),
            within_exit_profit_offset_usd_exact=str(lot_losses-old_losses),paid_fees_usd_exact=str(paid),
            allocated_entry_fees_usd_exact=str(allocated),exit_fees_usd_exact=str(exit_fees),unallocated_entry_fees_usd_exact=str(unallocated),
            signed_open_stop_cost_usd_exact=str(signed_open),conservative_open_cost_usd_exact=str(conservative),
            legacy_exposure_usd_exact=str(old_exposure),lot_exposure_usd_exact=str(exposure),
            lot_within_trade_budget=exposure<=cap,lot_within_daily_budget=prior+exposure<=daily))
    result=dict(format='fede_october_lot_reconciliation/v1',input_sha256=digest(q),legacy_review_sha256=base['review_sha256'],
        timeline=rows,legacy_peak_usd_exact=base['peak_conservative_exposure_usd_exact'],lot_peak_usd_exact=str(peak),
        legacy_within_trade_budget=base['within_trade_budget'],legacy_within_daily_budget=base['within_daily_budget'],
        lot_within_trade_budget=peak<=cap,lot_within_daily_budget=prior+peak<=daily,
        source_budget_policy_certified=False,broker_protection_authenticated=False,execution_authorized=False,
        trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,review_sha256=digest(result))

def fixture(side=1, split=False):
    def event(i,k,**kw):
        at=f'2026-10-09T14:00:{i:02d}+00:00'
        return dict(id=str(i),kind=k,at=at,known_at=at,evidence_ref='synthetic',**kw)
    def px(x):return x if side==1 else 200-x
    events=[event(1,'entry',price_ticks=px(100),contracts=2,fee_usd='1',confirmation_id=None),
        event(2,'confirmation',basis='30s_ifvg',reference_id='synthetic-gap'),
        event(3,'stop',stop_ticks=px(99),protected_reference='synthetic-low-or-high',confirmation_id='2'),
        event(4,'entry',price_ticks=px(120),contracts=2,fee_usd='1',confirmation_id='2')]
    if split:
        events.extend([event(5,'exit',price_ticks=px(110),contracts=2,fee_usd='1'),event(6,'exit',price_ticks=px(110),contracts=2,fee_usd='1')])
    else:events.append(event(5,'exit',price_ticks=px(110),contracts=4,fee_usd='2'))
    return dict(instrument='MNQ',side=side,cut='2026-10-09T14:01:00+00:00',
        plan=dict(known_at='2026-10-09T14:00:00+00:00',evidence_ref='synthetic',initial_stop_ticks=px(90),
            trade_budget_usd=30,daily_budget_usd=50,prior_daily_loss_usd=20,exit_fee_per_contract_usd='1/2',slippage_ticks=1),events=events)
def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=493 or p['source_trailing_rule'] is not None:raise ValueError('Source boundary changed')
    results=[]
    for side in (1,-1):
        for split in (False,True):
            q=fixture(side,split);r=review(q)
            results.append(dict(side=side,split_exit=split,review=r))
    return dict(section=494,parent_sha256=digest(p),scenarios=results,
        findings=['Legacy loss accounting nets FIFO pieces within each exit event; no profit credits across separate exit events.',
            'Optional lot-level comparison retains each negative FIFO piece independently, with exact proportional fees.',
            'Neither budget convention is certified as the Fede rule. No new gate or live integration.'],
        limitations=['Synthetic supplied events only. Stop scenario assumes declared slippage and fees, not guaranteed fill or loss.',
            'No source-selected swing, exact stop buffer, actual fill or 15s reconstruction. No historical V1/V2 result changes.'],
        trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    for c in r['scenarios']:
        print(c['side'],c['split_exit'],c['review']['timeline'][-1],flush=True)
