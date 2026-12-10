"""Liquidity relevance sensitivity; engineering comparators only, no Fede ranking."""
from collections import Counter
from datetime import datetime,timedelta
import json
from fede_historical_context import PUBLIC as PARENT,PRIVATE as CACHE
from fede_historical_geometry import ROOT,MANIFEST,TAPES,restore
from fede_historical_tapes import KIND,hashfile
from fede_2026_bound_context_review import digest
from fede_smt_pivot_audit import _confirmed_pivots

PUBLIC=ROOT/"reports/fede_liquidity_relevance_section216_2026-12-10.json"
AGES=(5,15,30)

def levels(bars,sec,opening):
    """Reference levels known at close; separate opening range and HTF pivots."""
    out=[]
    if len(bars)<opening:raise ValueError("Missing opening prefix")
    if opening:
        for side in (-1,1):
            p=min(b.low for b in bars[:opening]) if side==-1 else max(b.high for b in bars[:opening])
            out.append(dict(side=side,price=p,formed=opening-1,confirmed=opening-1,tf=0,width=0))
    for tf in (5,15):
        n=tf*60//sec
        agg=[]
        for j in range(0,len(bars)-n+1,n):
            a=bars[j:j+n]
            agg.append(dict(t=a[0].start,o=a[0].open,h=max(b.high for b in a),l=min(b.low for b in a),c=a[-1].close))
        for width in (1,2):
            lows,highs=_confirmed_pivots(agg,tf,width,width)
            for side,ps in ((-1,lows),(1,highs)):
                for p in ps:
                    out.append(dict(side=side,price=p.price,formed=(p.index+1)*n-1,confirmed=(p.index+width+1)*n-1,tf=tf,width=width))
    for r in out:
        side,p=r["side"],r["price"]
        beyond=lambda b:side*((b.high if side==1 else b.low)-p)
        r["first_reach"]=next((j for j in range(r["formed"]+1,len(bars)) if beyond(bars[j])>=0),None)
        j=next((j for j in range(r["confirmed"]+1,len(bars)) if beyond(bars[j])>0 and bars[j].low<=p<=bars[j].high and (side*(bars[j].open-p)<=0 or side*(bars[j-1].close-p)<=0)),None)
        r["penetration"]=j
        r["reclaim"]=next((k for k in range(j,len(bars)) if side*(bars[k].close-p)<0),None) if j is not None else None
    return out

def features(bars,sec,opening,i,side,gap,ctx,refs):
    if not opening-1<=i<len(bars) or not 0<=gap<i or side not in (-1,1):raise ValueError("Invalid cutoff")
    opp=[r for r in ctx["liquidity_refs"] if r["side"]==-side and r["reclaim"] is not None]
    if any(r["confirmed"]>i or r["reclaim"]>i or r["penetration"] is None or not r["confirmed"]<r["penetration"]<=r["reclaim"] for r in opp):
        raise ValueError("Noncausal context")
    f={}
    for age in AGES:
        recent=[r for r in opp if 0<(i-r["reclaim"])*sec<=age*60]
        f[f"prior_reclaim_{age}m"]=bool(recent)
        f[f"two_distinct_prices_{age}m"]=len({r["price"] for r in recent})>=2
        f[f"gap_known_before_penetration_{age}m"]=any(gap<r["penetration"] for r in recent)
    f["prior_reclaim_same_session"]=any(opening<=r["reclaim"]<i for r in opp)
    for tf in (0,5,15):
        # confirmed beforehand and first reclaim prior to trigger, not same-bar
        r=[x for x in refs if x["tf"]==tf and x["side"]==-side and x["confirmed"]<i and x["reclaim"] is not None and opening<=x["reclaim"]<i]
        f[f"prior_reclaim_tf{tf}_session"]=bool(r)
    # stricter no-reach comparator, including equal touches and gaps beyond,
    # measured from completion of the original pivot bar, not confirmation.
    target=[]
    for r in ctx["liquidity_refs"]:
        if r["side"]!=side or r["confirmed"]>i or side*(r["price"]-bars[i].close)<=0:continue
        if not any(side*((b.high if side==1 else b.low)-r["price"])>=0 for b in bars[r["ref"]+1:i+1]):
            target.append(r["price"])
    f["strict_unreached_target"]=bool(target)
    f["prior_aligned_contact"]=ctx["prior_poi_contact"]
    f["recent15_contact_target"]=f["prior_reclaim_15m"] and f["prior_aligned_contact"] and f["strict_unreached_target"]
    f["opening_range_contact_target"]=f["prior_reclaim_tf0_session"] and f["prior_aligned_contact"] and f["strict_unreached_target"]
    return f

def build():
    parent=json.loads(PARENT.read_text(encoding="utf-8"));cache=json.loads(CACHE.read_text(encoding="utf-8"))
    manifest=json.loads(MANIFEST.read_text(encoding="utf-8"));tapes=json.loads(TAPES.read_text(encoding="utf-8"))
    if parent["kind"]!=KIND or parent["source_assertions_added"] or parent["execution_authorized"] or digest(manifest["rows"])!=manifest["manifest_sha256"] or len(tapes)!=86 or len(manifest["rows"])!=86 or len(cache)!=172 or len(parent["rows"])!=172:raise ValueError("Unexpected source state")
    ix={(r["day"],r["session"],r["seconds"]):r for r in parent["rows"]}
    ex={(r["day"],r["session"],r["seconds"]):r for r in cache}
    if len(ix)!=172 or set(ix)!=set(ex):raise ValueError("Context identity mismatch")
    rows=[];tot=Counter();by={};checked=0;seen=set()
    for record,row in zip(tapes,manifest["rows"]):
        t=restore(record,row)
        for sec,bars in ((30,t.half),(60,t.minute)):
            key=(row["day"],row["session"],sec);w=ex[key]
            if digest(w["packets"])!=ix[key]["packet_sha256"]:raise ValueError("Packet hash mismatch")
            opening=120*60//sec;refs=levels(bars,sec,opening)
            c=Counter();records=[]
            for n,q in enumerate(w["packets"]):
                ident=q["identity"];ctx=w["contexts"][q["context_key"]]
                if digest(ctx)!=q["context_sha256"] or digest(ident)!=q["record_id"] or q["record_id"] in seen or q["source_model"] is not None or q["source_opportunity"] is not None or q["execution_authorized"]:raise ValueError("Invalid packet")
                seen.add(q["record_id"])
                i,side=map(int,q["context_key"].split(":"))
                if (ident["day"],ident["session"],ident["seconds"])!=key or ident["side"]!=side or ident["cut"]!=(bars[i].start+timedelta(seconds=sec)).isoformat():raise ValueError("Cutoff identity mismatch")
                f=features(bars,sec,opening,i,side,ident["gap_index"],ctx,refs)
                if n==0 or n==len(w["packets"])-1:
                    short=bars[:i+1]
                    if f!=features(short,sec,opening,i,side,ident["gap_index"],ctx,levels(short,sec,opening)):raise ValueError("Future-sensitive features")
                    checked+=1
                c["records"]+=1
                for k,v in f.items():c[k]+=v
                records.append([q["record_id"],f])
            tot.update(c);by.setdefault(t.session+"_"+str(sec),Counter()).update(c)
            rows.append(dict(day=key[0],session=key[1],seconds=sec,counts=dict(c),feature_sha256=digest(records)))
    if tot["records"]!=6351:raise ValueError("Unexpected record count")
    return dict(kind=KIND,parent_sha256=hashfile(PARENT),manifest_sha256=manifest["manifest_sha256"],
        recency_minutes=list(AGES),counts=dict(tot),by_session_cadence={k:dict(v) for k,v in by.items()},
        prefix_feature_checks=checked,rows=rows,source_selected_opportunities=0,source_assertions_added=0,
        source_filter_selected=None,untouched_holdout=False,execution_authorized=False,backtest_trades=0)
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
