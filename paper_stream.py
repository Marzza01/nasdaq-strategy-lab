"""Incremental paper execution. No broker or order routing. Offline smoke test only."""
import json,pathlib,unittest
from datetime import datetime,timezone
from collections import Counter
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from backtest import signals
from profile_replay import signals as profile_signals
ROOT=pathlib.Path(__file__).resolve().parent
class Paper:
    def __init__(self,point=20,fee=5,slip=.25):
        self.point=point;self.fee=fee;self.slip=slip
        self.last=-1;self.minute=None;self.bar=None;self.bars=[];self.hist={}
        self.positions={k:None for k in ('A','B','C')};self.ledger={k:[] for k in self.positions}
        self.last_price=None;self.signal_count=0
    def close_bar(self):
        self.bars.append(self.bar)
        a,b,_=signals(self.bars)[-1]
        profile,_=profile_signals(self.bars,self.hist)
        c=profile[-1][0] if profile[-1][0]==b else 0
        return dict(A=a,B=b,C=c)
    def close(self,k,ns,raw,reason):
        p=self.positions[k];side=p['side'];exit=raw-side*self.slip
        self.ledger[k].append(dict(entry_ns=p['ns'],exit_ns=ns,signal_minute=p['signal_minute'],side=side,net=round((exit-p['entry'])*side*self.point-self.fee,2),reason=reason))
        self.positions[k]=None
    def feed(self,ns,price,volume,buy,sell):
        if ns<self.last:raise ValueError('unordered stream')
        if buy+sell!=volume or min(buy,sell)<0 or volume<=0:raise ValueError('unclassified volume')
        minute=ns//60000000000
        previous=self.minute
        new=minute!=previous
        pending={}
        if new and self.bar is not None:
            if minute!=previous+1:raise ValueError('minute gap: halt and reconcile')
            pending=self.close_bar();self.signal_count+=sum(bool(s) for s in pending.values())
        self.last=ns;self.last_price=price
        for k,p in list(self.positions.items()):
            if p is None:continue
            side=p['side'];stop=p['entry']-side*20;target=p['entry']+side*30
            if (price-stop)*side<=0:self.close(k,ns,price,'stop')
            elif (price-target)*side>=0:self.close(k,ns,target,'target')
            elif ns-p['ns']>=900000000000:self.close(k,ns,price,'time')
            pending.pop(k,None)
        for k,side in pending.items():
            if side and self.positions[k] is None:
                self.positions[k]=dict(side=side,entry=price+side*self.slip,ns=ns,signal_minute=previous)
        if new:
            self.minute=minute
            self.bar=dict(t=datetime.fromtimestamp(minute*60,timezone.utc),o=price,h=price,l=price,c=price,v=0,d=0,pv=0)
        b=self.bar;b['h']=max(b['h'],price);b['l']=min(b['l'],price);b['c']=price;b['v']+=volume;b['d']+=buy-sell;b['pv']+=price*volume
        self.hist.setdefault(minute,Counter())[round(price/2)*2]+=volume
    def finish(self):
        for k,p in list(self.positions.items()):
            if p is not None:self.close(k,self.last,self.last_price,'session_end')
        return {k:dict(trades=len(v),net_usd=round(sum(x['net'] for x in v),2),ledger=v) for k,v in self.ledger.items()}

def main():
    f=next((ROOT/'data'/'sample').rglob('NQZ6*ticks.parquet'))
    t=pq.read_table(f,columns=['ts','price','volume','ask_sz','bid_sz'])
    ns=pc.cast(t['ts'],pa.int64()).to_pylist()
    cols=[t[k].to_pylist() for k in ('price','volume','ask_sz','bid_sz')]
    paper=Paper();n=0
    for stamp,p,v,a,b in zip(ns,*cols,strict=True):
        if 870<=stamp//60000000000%1440<990:
            paper.feed(stamp,p,v,a,b);n+=1
    models=paper.finish()
    for m in models.values():
        assert all((r['signal_minute']+1)*60000000000<=r['entry_ns']<=r['exit_ns'] for r in m['ledger'])
    report=dict(status='offline_stream_smoke_test_not_live',instrument='NQZ6',date='2026-11-09',ticks_processed=n,signals=paper.signal_count,models=models)
    (ROOT/'reports'/'paper_stream_smoke.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({**report,'models':{k:{a:b for a,b in v.items() if a!='ledger'} for k,v in models.items()}},indent=2))
if __name__=='__main__':main()

