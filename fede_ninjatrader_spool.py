"""NinjaTrader local closed-bar spool adapter; permission declaration is not entitlement verification."""
from datetime import datetime,timedelta,timezone
from pathlib import Path
from time import monotonic,sleep
import re
from fede_2026_opportunity_ledger_review import clock,ident
from fede_live_transport_supervisor import TransportIntegrityError

FEED="ninjatrader_desktop_local"

def validate_permission(p,*,contract,now):
    if not isinstance(p,dict) or set(p)!={"kind","feed_id","contract","expires_at","evidence_ref","local_export","local_storage","programmatic_analysis","no_real_orders"}:
        raise TransportIntegrityError("Explicit permission declaration required")
    if p["kind"]!="declared_provider_permission" or p["feed_id"]!=FEED or p["contract"]!=contract:
        raise TransportIntegrityError("Permission scope mismatch")
    if any(p[k] is not True for k in ("local_export","local_storage","programmatic_analysis","no_real_orders")):
        raise TransportIntegrityError("Permission scope incomplete")
    ident(p["evidence_ref"])
    if clock(now)>=clock(datetime.fromisoformat(p["expires_at"])):raise TransportIntegrityError("Permission expired")

class NinjaTraderSpool:
    def __init__(self,store,folder,*,permission,now):
        self.store=store;self.folder=Path(folder).resolve(strict=True);self.now=now
        if not self.folder.is_dir():raise TransportIntegrityError("Private spool directory required")
        self.contract=store.observer.config["contract"]
        self.permission=permission
        if store.observer.config["feed_id"]!=FEED:raise TransportIntegrityError("NinjaTrader feed identity required")
        self._permit()
    def _permit(self):
        validate_permission(self.permission,contract=self.contract,now=self.now())
    def _check(self):
        self._permit()
        if (self.folder/"FAULT").exists():raise TransportIntegrityError("Exporter fault requires manual reconciliation")
    def connect(self):
        self._check()
        return dict(feed_id=FEED,contract=self.contract)
    def _read(self,close):
        key=close.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        stem=self.contract+"_"+key
        data={}
        for mode in ("historical","realtime"):
            path=self.folder/(stem+"."+mode+".bar")
            if path.exists():
                if path.is_symlink() or not path.is_file() or path.stat().st_size>512:raise TransportIntegrityError("Invalid bar file")
                data[mode]=path.read_text(encoding="utf-8")
        if not data:return None,False
        if len(set(data.values()))!=1:raise TransportIntegrityError("Conflicting exporter history")
        a=next(iter(data.values())).split(",")
        if len(a)!=7 or a[:2]!=[self.contract,key] or any(not re.fullmatch(r"[1-9][0-9]{0,15}",v) for v in a[2:]):
            raise TransportIntegrityError("Invalid exporter bar")
        o,h,l,c,v=map(int,a[2:])
        if not l<=min(o,c)<=max(o,c)<=h:raise TransportIntegrityError("Invalid exporter OHLC")
        return dict(close_at=close.isoformat(),open_ticks=o,high_ticks=h,low_ticks=l,close_ticks=c,volume=v,
            feed_id=FEED,contract=self.contract,seconds=30,finalized=True),"realtime" in data
    def fetch(self,start,end):
        self._check()
        a,b=clock(start),clock(end);step=timedelta(seconds=30)
        if not self.store.observer.prefix_start<=a<=b<=self.store.observer.end or (b-a)%step:
            raise TransportIntegrityError("Invalid backfill scope")
        out=[]
        while a<b:
            a+=step;r,_=self._read(a)
            if r is None:break
            out.append(r)
        return out
    def receive(self,timeout_seconds):
        if type(timeout_seconds) is not int or not 1<=timeout_seconds<=30:raise TransportIntegrityError("Bounded timeout required")
        deadline=monotonic()+timeout_seconds
        close=self.store.observer.prefix_start+timedelta(seconds=30*(self.store.count+1))
        while True:
            self._check()
            if close>self.store.observer.end:return None
            row,realtime=self._read(close)
            if row is not None and realtime and close<=clock(self.now()):return row
            # Historical bars never enter the ordinary receipt path; supervisor backfills on stale halt.
            remaining=deadline-monotonic()
            if remaining<=0:return None
            sleep(min(.05,remaining))
