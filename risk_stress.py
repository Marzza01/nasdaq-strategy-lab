"""Closed-trade stress screen; no intratrade path, no proof of future performance."""
import json, pathlib, math, random, statistics
ROOT=pathlib.Path(__file__).resolve().parent

def metrics(days,extra=0.0):
    if not math.isfinite(extra) or extra<0:raise ValueError('invalid extra cost')
    equity=peak=dd=0.; streak=worst=0; wins=losses=0; gain=loss=0.; count=0
    daily=[]
    for day in days:
        subtotal=0.
        for trade in day['ledger']:
            net=float(trade['net'])-extra
            if not math.isfinite(net):raise ValueError('invalid trade')
            count+=1;equity+=net;subtotal+=net
            peak=max(peak,equity);dd=max(dd,peak-equity)
            if net<0:
                losses+=1;loss-=net;streak+=1;worst=max(worst,streak)
            else:
                streak=0
                if net>0:wins+=1;gain+=net
        daily.append(subtotal)
    return dict(sessions=len(days),trades=count,wins=wins,losses=losses,net_usd=round(equity,2),closed_drawdown_usd=round(dd,2),max_consecutive_losses=worst,profit_factor=round(gain/loss,3) if loss else None,expectancy_usd=round(equity/count,2) if count else None,worst_session_usd=round(min(daily),2) if daily else None)

def bootstrap(days,extra=0.,runs=1000,seed=20261128):
    # Resample whole sessions; ignores serial dependence across days.
    if len(days)<30:return None
    rng=random.Random(seed); nets=[];dds=[]
    for _ in range(runs):
        m=metrics(rng.choices(days,k=len(days)),extra)
        nets.append(m['net_usd']);dds.append(m['closed_drawdown_usd'])
    nets.sort();dds.sort()
    return dict(runs=runs,seed=seed,net_p05=nets[int(.05*(runs-1))],net_p50=nets[int(.50*(runs-1))],net_p95=nets[int(.95*(runs-1))],drawdown_p95=dds[int(.95*(runs-1))],positive_fraction=round(sum(n>0 for n in nets)/runs,3))

def main():
    results={}
    for name in ('mnq_multiday','smt_april'):
        r=json.loads((ROOT/'reports'/f'{name}.json').read_text(encoding='utf-8'))
        for model,days in r['details'].items():
            results[f'{name}/{model}']={'extra_round_trip_cost_usd':{str(c):metrics(days,c) for c in (0,1,2,5)},'session_bootstrap_baseline':bootstrap(days)}
    h=json.loads((ROOT/'reports'/'hybrid_replay.json').read_text(encoding='utf-8'))
    for model,m in h['models'].items():
        days=[dict(ledger=m['ledger'])]
        results[f'hybrid_nq_seen_day/{model}']={'extra_round_trip_cost_usd':{str(c):metrics(days,c) for c in (0,5,10,20)},'session_bootstrap_baseline':None}
    report=dict(status='exploratory_closed_trade_stress',limitations=['extra costs are additive to original simulated costs; no fill changes','separate NQ and MNQ instruments, no pooled results','bootstrap is conditional on observed days and ignores cross-day dependence','fewer than 30 sessions suppress bootstrap; even 30 is not proof','no intratrade equity or independent validation'],results=results)
    (ROOT/'reports'/'risk_stress.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    for k,v in results.items():
        print(k, json.dumps(v))
if __name__=='__main__':main()

