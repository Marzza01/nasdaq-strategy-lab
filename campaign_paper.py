"""Persistent flat-session virtual books. Interrupted sessions require manual reconciliation."""
import json,math,os,pathlib
from datetime import date
from risk_paper import RiskPaper

KEYS=('A','B','C')
def atomic(path,value):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8') as f:
        json.dump(value,f,indent=2,allow_nan=False)
        f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)

class CampaignPaper(RiskPaper):
    def __init__(self,path,session,**kwargs):
        super().__init__(**kwargs)
        self.path=pathlib.Path(path)
        self.expected_day=(date.fromisoformat(session)-date(1970,1,1)).days
        self.session=session
        self.config=dict(balance=self.balance,point=self.point,fee=self.fee,slip=self.slip,daily_loss=self.daily_loss,trailing_loss=self.trailing_loss,model='A_migration_B_SMT_C_context_v1')
        state=json.loads(self.path.read_text(encoding='utf-8')) if self.path.exists() else dict(version=1,config=self.config,completed=[],active=None)
        if state['version']!=1 or state['config']!=self.config:raise ValueError('campaign configuration mismatch')
        if state['active'] is not None:raise ValueError('unfinished session: reconcile manually')
        days=state['completed']
        if days and session<=days[-1]['date']:raise ValueError('duplicate or unordered session')
        if days:
            for k in KEYS:
                b=days[-1]['books'][k]
                self.realized[k]=b['closing_virtual_balance']-self.balance
                self.peaks[k]=b['peak_estimated_equity']
                self.drawdown[k]=b['max_estimated_equity_drawdown']
                self.halted[k]=b['permanent_halt']
                if not all(math.isfinite(x) for x in (self.realized[k],self.peaks[k],self.drawdown[k])):raise ValueError('invalid persisted equity')
        self.opening={k:self.balance+self.realized[k] for k in KEYS}
        self.state=state
        self.state['active']=session
        self.done=False
        atomic(self.path,self.state)

    def close_bar(self):
        # Bypass single-session risk gate, use current daily opening and cumulative peak.
        from multi_paper import MultiPaper
        s=MultiPaper.close_bar(self)
        planned=(20+self.slip)*self.point+self.fee
        for k in s:
            equity=self.balance+self.realized[k]
            if self.halted[k] or equity-planned<=max(self.opening[k]-self.daily_loss,self.peaks[k]-self.trailing_loss):
                s[k]=0
        return s

    def check_risk(self,ns,price):
        for k in KEYS:
            eq=self.equity(k,price)
            self.peaks[k]=max(self.peaks[k],eq)
            self.drawdown[k]=max(self.drawdown[k],self.peaks[k]-eq)
            trailing=self.peaks[k]-eq>=self.trailing_loss
            daily=self.opening[k]-eq>=self.daily_loss
            reason='trailing_loss' if trailing else 'daily_loss' if daily else None
            if reason and (not self.halted[k] or (trailing and self.halted[k]['reason']!='trailing_loss')):
                self.halted[k]=dict(reason=reason,ns=ns,estimated_equity=round(eq,2))
                if self.positions[k] is not None:self.close(k,ns,price,'risk_'+reason)

    def feed(self,ns,price,volume,buy,sell):
        if self.done:raise ValueError('session finished')
        if ns//86400000000000!=self.expected_day:raise ValueError('wrong UTC session date')
        super().feed(ns,price,volume,buy,sell)

    def finish(self):
        if self.done or self.last_price is None:raise ValueError('finished or empty session')
        models=super().finish()
        for k,m in models.items():
            m['opening_virtual_balance']=self.opening[k]
            m['closing_virtual_balance']=round(self.balance+self.realized[k],2)
            m['peak_estimated_equity']=self.peaks[k]
            m['permanent_halt']=self.halted[k] if self.halted[k] and self.halted[k]['reason']=='trailing_loss' else None
        self.state['completed'].append(dict(date=self.session,books=models))
        self.state['active']=None
        atomic(self.path,self.state)
        self.done=True
        return models

