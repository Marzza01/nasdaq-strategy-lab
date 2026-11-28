"""Single-session paper risk controls, hypothetical limits, no broker."""
import json,math,pathlib
from multi_paper import MultiPaper
from fast_replay import fast_bars
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
ROOT=pathlib.Path(__file__).resolve().parent
class RiskPaper(MultiPaper):
    def __init__(self,*args,daily_loss=500,trailing_loss=1000,**kwargs):
        super().__init__(*args,**kwargs)
        if not all(math.isfinite(x) and x>0 for x in (daily_loss,trailing_loss,self.point)) or not all(math.isfinite(x) and x>=0 for x in (self.fee,self.slip)):
            raise ValueError('invalid risk or execution parameters')
        self.daily_loss=daily_loss;self.trailing_loss=trailing_loss
        self.realized={k:0. for k in self.positions}
        self.peaks={k:self.balance for k in self.positions}
        self.drawdown={k:0. for k in self.positions}
        self.halted={k:None for k in self.positions}
        self.session_day=None
    def close(self,k,ns,raw,reason):
        super().close(k,ns,raw,reason)
        self.realized[k]+=self.ledger[k][-1]['net']
    def close_bar(self):
        s=super().close_bar()
        # Reserve planned stop loss; gaps may exceed it.
        planned=(20+self.slip)*self.point+self.fee
        for k in s:
            equity=self.balance+self.realized[k]
            if self.halted[k] or equity-planned<=max(self.balance-self.daily_loss,self.peaks[k]-self.trailing_loss):
                s[k]=0
        return s
    def equity(self,k,price):
        p=self.positions[k]
        unrealized=0. if p is None else (price-p['side']*self.slip-p['entry'])*p['side']*self.point-self.fee
        return self.balance+self.realized[k]+unrealized
    def check_risk(self,ns,price):
        for k in self.positions:
            eq=self.equity(k,price)
            self.peaks[k]=max(self.peaks[k],eq)
            self.drawdown[k]=max(self.drawdown[k],self.peaks[k]-eq)
            reason='daily_loss' if self.balance-eq>=self.daily_loss else 'trailing_loss' if self.peaks[k]-eq>=self.trailing_loss else None
            if reason and not self.halted[k]:
                self.halted[k]=dict(reason=reason,ns=ns,estimated_equity=round(eq,2))
                if self.positions[k] is not None:self.close(k,ns,price,'risk_'+reason)
    def feed(self,ns,price,volume,buy,sell):
        day=ns//86400000000000
        if self.session_day is not None and day!=self.session_day:raise ValueError('single-session engine; explicit daily reset required')
        if not math.isfinite(price) or price<=0:raise ValueError('invalid price')
        super().feed(ns,price,volume,buy,sell)
        self.session_day=day
        self.check_risk(ns,price)
    def finish(self):
        models=super().finish()
        if self.last_price is not None:self.check_risk(self.last,self.last_price)
        for k,m in models.items():
            m['max_estimated_equity_drawdown']=round(self.drawdown[k],2)
            m['risk_halt']=self.halted[k]
        return models

def main():
    data=ROOT/'data'/'sample'
    p=next(data.rglob('NQZ6*ticks.parquet'))
    refs={int(b['t'].timestamp())//60:b for b in fast_bars(next(data.rglob('ESZ6*ticks.parquet')))}
    t=pq.read_table(p,columns=['ts','price','volume','ask_sz','bid_sz'])
    ns=pc.cast(pc.cast(t['ts'],pa.timestamp('ns',tz=t['ts'].type.tz)),pa.int64()).to_pylist()
    cols=[t[k].to_pylist() for k in ('price','volume','ask_sz','bid_sz')]
    engine=RiskPaper();n=0
    for stamp,price,volume,buy,sell in zip(ns,*cols,strict=True):
        minute=stamp//60000000000
        if not 870<=minute%1440<990:continue
        if engine.minute is not None and minute!=engine.minute:engine.submit_closed_reference(refs[engine.minute])
        engine.feed(stamp,price,volume,buy,sell);n+=1
    models=engine.finish()
    report=dict(status='offline_risk_replay_seen_session',instrument='NQZ6',date='2026-11-09',ticks=n,rules=dict(balance=25000,daily_loss=500,trailing_loss=1000),limitations=['single session','estimated liquidation using trade prices, not actual quotes','gap can overshoot limits','not provider compliance','no live feed'],models=models)
    (ROOT/'reports'/'risk_paper.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in models.items()}},indent=2))
if __name__=='__main__':main()

