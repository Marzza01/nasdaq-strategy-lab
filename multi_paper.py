"""Offline integration of latest model candidates into streaming paper engine.
Reference bars must be finalized by the upstream adapter before execution.
No broker, no live feed, no order routing.
"""
import json,pathlib,math
from paper_stream import Paper
from backtest import signals
from amt_migration import migration,confirm
from smt_replay import smt,filtered
from hybrid_replay import combine
from fast_replay import fast_bars
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
ROOT=pathlib.Path(__file__).resolve().parent

class MultiPaper(Paper):
    def __init__(self,point=20,fee=5,slip=.25,balance=25000):
        super().__init__(point,fee,slip)
        if not math.isfinite(balance) or balance<=0:raise ValueError('invalid virtual balance')
        self.balance=balance
        self.reference=[]
        self.pending_reference=None
    def submit_closed_reference(self,bar):
        minute=int(bar['t'].timestamp())//60
        if self.minute is None or minute!=self.minute or self.pending_reference is not None:
            raise ValueError('reference must match current unclosed primary minute exactly once')
        if not all(math.isfinite(bar[x]) for x in ('h','l','c')) or not bar['l']<=bar['c']<=bar['h']:
            raise ValueError('invalid reference bar')
        self.pending_reference=dict(bar)
    def close_bar(self):
        if self.pending_reference is None:
            raise ValueError('missing finalized reference: halt and reconcile')
        self.reference.append(self.pending_reference)
        self.pending_reference=None
        self.bars.append(self.bar)
        base=signals(self.bars)
        r=migration(self.bars,self.hist)
        a=confirm(base,r)
        b=filtered(base,smt(self.bars,self.reference))
        _,c=combine(a,b,r)
        return dict(A=a[-1][0],B=b[-1][1],C=c[-1][2])
    def finish(self):
        models=super().finish()
        for m in models.values():
            m['opening_virtual_balance']=self.balance
            m['closing_virtual_balance']=round(self.balance+m['net_usd'],2)
        return models

def main():
    data=ROOT/'data'/'sample'
    p=next(data.rglob('NQZ6*ticks.parquet'))
    refs={int(b['t'].timestamp())//60:b for b in fast_bars(next(data.rglob('ESZ6*ticks.parquet')))}
    t=pq.read_table(p,columns=['ts','price','volume','ask_sz','bid_sz'])
    ns=pc.cast(pc.cast(t['ts'],pa.timestamp('ns',tz=t['ts'].type.tz)),pa.int64()).to_pylist()
    cols=[t[k].to_pylist() for k in ('price','volume','ask_sz','bid_sz')]
    engine=MultiPaper();n=0
    for stamp,price,volume,buy,sell in zip(ns,*cols,strict=True):
        minute=stamp//60000000000
        if not 870<=minute%1440<990:continue
        if engine.minute is not None and minute!=engine.minute:
            engine.submit_closed_reference(refs[engine.minute])
        engine.feed(stamp,price,volume,buy,sell);n+=1
    models=engine.finish()
    assert len(engine.reference)==len(engine.bars)==119
    for m in models.values():
        assert all((r['signal_minute']+1)*60000000000<=r['entry_ns']<=r['exit_ns'] for r in m['ledger'])
    report=dict(status='offline_dual_market_replay_not_live',date='2026-11-09',instrument='NQZ6',reference='ESZ6',primary_ticks=n,closed_reference_bars=len(engine.reference),model_versions={'A':'migration','B':'IFVG_SMT','C':'SMT_value_context'},limitations=['precomputed ES bars exposed only at minute boundary','no live feed or quote-aware execution','no account risk gate yet','previously seen session'],models=models)
    (ROOT/'reports'/'multi_paper_smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in models.items()}},indent=2))
if __name__=='__main__':main()

