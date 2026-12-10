"""Source-scoped sequence sensitivity on exposed historical packets, never classification."""
from collections import Counter
from datetime import timedelta
import json
from fede_historical_context import PUBLIC as PARENT,PRIVATE as CACHE
from fede_historical_geometry import ROOT,MANIFEST,TAPES,restore
from fede_historical_tapes import KIND,hashfile
from fede_2026_bound_context_review import digest
from fede_2026_ifvg import detect_fvgs
from fede_ifvg_version_scope import cues,window
from fede_smt_pivot_audit import _confirmed_pivots
PUBLIC=ROOT/"reports/fede_model_sequence_section217_2026-12-10.json"
CAP=ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt"
CAP_HASH="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"
TFS=(3,5,15)

def inventory(bars,sec):
    piv=[];gaps=[]
    for tf in TFS:
        n=tf*60//sec
        if bars[0].start.minute%tf or bars[0].start.second:raise ValueError("Unaligned origin")
        agg=[]
        for i in range(0,len(bars)-n+1,n):
            a=bars[i:i+n]
            agg.append(dict(t=a[0].start,o=a[0].open,h=max(b.high for b in a),l=min(b.low for b in a),c=a[-1].close))
        for width in (1,2):
            low,high=_confirmed_pivots(agg,tf,width,width)
            for side,ps in ((-1,low),(1,high)):
                for p in ps:
                    piv.append(dict(tf=tf,width=width,side=side,price=p.price,
                        pivot=(p.index+1)*n-1,confirmed=(p.index+width+1)*n-1))
        for g in detect_fvgs(agg):
            f=(g.created_index+1)*n-1
            # A near-edge reach or gap beyond it counts as reached.
            reach=next((i for i in range(f+1,len(bars)) if
                (bars[i].low<=g.upper if g.direction==1 else bars[i].high>=g.lower)),None)
            gaps.append(dict(tf=tf,side=g.direction,formed=f,lower=g.lower,upper=g.upper,reach=reach))
    return piv,gaps

def structure(piv,tf,w,i):
    known=sorted((r for r in piv if r["tf"]==tf and r["width"]==w and r["confirmed"]<=i),key=lambda r:(r["pivot"],r["side"]))
    hi=[r for r in known if r["side"]==1][-2:];lo=[r for r in known if r["side"]==-1][-2:]
    direction=None
    if len(hi)==len(lo)==2:
        dh=hi[1]["price"]-hi[0]["price"];dl=lo[1]["price"]-lo[0]["price"]
        direction=1 if dh>0 and dl>0 else -1 if dh<0 and dl<0 else None
    last=known[-4:];ordered=None
    if len(last)==4 and len({r["pivot"] for r in last})==4 and (len(known)==4 or known[-5]["pivot"]!=last[0]["pivot"]):
        a,b,c,d=last;side=a["side"]
        if [r["side"] for r in last]==[side,-side,side,-side] and side*(c["price"]-a["price"])>0 and side*(d["price"]-b["price"])>0 and side*(c["price"]-d["price"])>0:
            ordered=(side,c["pivot"],d["confirmed"])
    return direction,ordered

def features(bars,sec,opening,i,side,ctx,piv,gaps):
    if not opening-1<=i<len(bars):raise ValueError("Invalid cutoff")
    f={}
    prior=[r for r in ctx["liquidity_refs"] if r["side"]==-side and r["confirmed"]<opening and r["penetration"] is not None and r["reclaim"] is not None and opening<=r["penetration"]<=r["reclaim"]<i]
    aligned=[r for r in ctx["poi_refs"] if r["side"]==side and r["overlap"] is not None and r["overlap"]<i and r["strict_beyond"] is None]
    if sec==60:
        for limit in (5,15,30):
            prices={r["price"] for r in prior if (r["penetration"]-opening+1)*sec<=limit*60}
            f[f"m1_two_preopen_levels_{limit}m"]=len(prices)>=2
            f[f"m1_two_preopen_levels_{limit}m_contact"]=len(prices)>=2 and bool(aligned)
        # Sequence alternative: expansion pivot before POI overlap and completed
        # pullback pivot confirmation before IFVG. No breakout after trigger needed.
        for tf in (5,15):
            for w in (1,2):
                d,o=structure(piv,tf,w,i)
                f[f"m2_tf{tf}_w{w}_aligned"]=d==side
                f[f"m2_tf{tf}_w{w}_sequence"]=bool(o and o[0]==side and o[2]<i and any(z["tf"]==5 and o[1]<z["overlap"]<i for z in aligned))
    else:
        for tf in TFS:
            dst=[r for r in gaps if r["tf"]==tf and r["formed"]<=i and r["side"]==-side and (r["reach"] is None or r["reach"]>i) and
                (r["lower"]>bars[i].close if side==1 else r["upper"]<bars[i].close)]
            f[f"m3_unreached_destination_tf{tf}"]=bool(dst)
            f[f"m3_destination_contact_tf{tf}"]=bool(dst) and bool(aligned) and ctx["prior_reclaim"]
        for tf in (5,15):
            for w in (1,2):
                d,_=structure(piv,tf,w,i)
                f[f"m3_tf{tf}_w{w}_opposed_local_structure"]=d==-side
                f[f"m3_tf{tf}_w{w}_retracement_context"]=d==-side and f["m3_destination_contact_tf3"]
    return f

def build():
    if hashfile(CAP)!=CAP_HASH:raise ValueError("Caption changed")
    c=cues(CAP.read_bytes())
    for a,b,terms in [(866,899,("toma de liquidez","fair value gap","invalidarlo")),
        (901,941,("retroceso","no alcanz","bajista")),
        (1041,1065,("5 minutos","un minuto","modelo")),
        (1172,1190,("apertura","manipula","este otro","cierra"))]:
        if not all(t in window(c,a,b) for t in terms):raise ValueError("Caption context mismatch")
    p=json.loads(PARENT.read_text(encoding="utf-8"));m=json.loads(MANIFEST.read_text(encoding="utf-8"))
    cache=json.loads(CACHE.read_text(encoding="utf-8"));tapes=json.loads(TAPES.read_text(encoding="utf-8"))
    if p["kind"]!=KIND or p["source_assertions_added"] or p["execution_authorized"] or digest(m["rows"])!=m["manifest_sha256"] or len(tapes)!=86 or len(m["rows"])!=86 or len(cache)!=172 or len(p["rows"])!=172:raise ValueError("Parent identity")
    ix={(r["day"],r["session"],r["seconds"]):r for r in p["rows"]};ex={(r["day"],r["session"],r["seconds"]):r for r in cache}
    if len(ix)!=172 or set(ix)!=set(ex):raise ValueError("Parent cohort")
    totals={};rows=[];checked=0;seen=set()
    for tape,row in zip(tapes,m["rows"]):
        t=restore(tape,row)
        for sec,bars in ((30,t.half),(60,t.minute)):
            key=(row["day"],row["session"],sec);w=ex[key];opening=120*60//sec
            if digest(w["packets"])!=ix[key]["packet_sha256"]:raise ValueError("Packet hash mismatch")
            piv,gaps=inventory(bars,sec);counts=Counter();records=[]
            for j,q in enumerate(w["packets"]):
                ident=q["identity"];i,side=map(int,q["context_key"].split(":"));ctx=w["contexts"][q["context_key"]]
                if digest(ctx)!=q["context_sha256"] or digest(ident)!=q["record_id"] or q["record_id"] in seen or q["source_model"] is not None or q["source_opportunity"] is not None or q["execution_authorized"]:raise ValueError("Unexpected packet")
                if (ident["day"],ident["session"],ident["seconds"])!=key or ident["side"]!=side or ident["cut"]!=(bars[i].start+timedelta(seconds=sec)).isoformat():raise ValueError("Cutoff mismatch")
                seen.add(q["record_id"]);f=features(bars,sec,opening,i,side,ctx,piv,gaps)
                if j==0 or j==len(w["packets"])-1:
                    short=bars[:i+1]
                    if f!=features(short,sec,opening,i,side,ctx,*inventory(short,sec)):raise ValueError("Future-sensitive sequence")
                    checked+=1
                counts["records"]+=1
                for k,v in f.items():counts[k]+=v
                records.append([q["record_id"],f])
            totals.setdefault(str(sec),Counter()).update(counts)
            rows.append(dict(day=key[0],session=key[1],seconds=sec,counts=dict(counts),feature_sha256=digest(records)))
    if len(seen)!=6351:raise ValueError("Record count")
    return dict(kind=KIND,caption_sha256=CAP_HASH,parent_sha256=hashfile(PARENT),counts_by_cadence={k:dict(v) for k,v in totals.items()},
        prefix_checks=checked,rows=rows,source_filter_selected=None,source_assertions_added=0,source_selected_opportunities=0,
        execution_authorized=False,untouched_holdout=False,backtest_trades=0)
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
