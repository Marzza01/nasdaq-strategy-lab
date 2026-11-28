"""Offline hypothetical evaluation; closed trades only, not an Apex rule replica."""
import json,pathlib,math
from dataclasses import dataclass,asdict
ROOT=pathlib.Path(__file__).resolve().parent
@dataclass(frozen=True)
class Rules:
    balance:float=25000
    target:float=1500
    trailing_loss:float=1000
    daily_loss:float=500
    def __post_init__(self):
        if not all(math.isfinite(x) and x>0 for x in (self.balance,self.target,self.trailing_loss,self.daily_loss)):raise ValueError('invalid rules')

def evaluate(days,rules=Rules()):
    equity=peak=rules.balance; count=0; maxdd=0; sessions=0; daily_worst=0; status='incomplete'; reason=None
    prev=''
    for day in days:
        date=day['date']
        if date<=prev:raise ValueError('sessions not ordered')
        prev=date;sessions+=1;opening=equity;last=''
        for trade in day['ledger']:
            if not last<=trade['entry']<=trade['exit']:raise ValueError('overlapping or unordered trades')
            last=trade['exit'];net=float(trade['net'])
            if not math.isfinite(net):raise ValueError('invalid net')
            equity+=net;count+=1;peak=max(peak,equity);maxdd=max(maxdd,peak-equity)
            daily_worst=max(daily_worst,opening-equity)
            if opening-equity>=rules.daily_loss or peak-equity>=rules.trailing_loss:
                status='closed_trade_limit_breached';reason='daily_loss' if opening-equity>=rules.daily_loss else 'trailing_loss';break
            # Target is only a screening result: intratrade equity and provider rules not available.
            if equity-rules.balance>=rules.target:status='target_reached_unverified';reason='target';break
        if reason:break
    return dict(status=status,reason=reason,sessions=sessions,trades=count,net_usd=round(equity-rules.balance,2),max_closed_drawdown_usd=round(maxdd,2),worst_daily_closed_loss_usd=round(daily_worst,2))

def main():
    rules=Rules();results={}
    for name in ('mnq_multiday','smt_april'):
        r=json.loads((ROOT/'reports'/f'{name}.json').read_text(encoding='utf-8'))
        for model,days in r['details'].items():
            results[f'{name}/{model}']=evaluate(days,rules)
    report=dict(status='offline_hypothetical_screen_not_provider_compliance',rules=asdict(rules),limitations=['closed trade equity only','no intratrade mark-to-market or live execution','no evaluation fees, consistency, expiry or payout rules','stop at target or first breach; no reset'],results=results)
    (ROOT/'reports'/'funding_screen.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()

