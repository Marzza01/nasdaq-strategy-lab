"""Cutoff-only historical review packets, without selecting Fede opportunities."""
from collections import Counter
from datetime import timedelta
import json
from fede_historical_geometry import ROOT,MANIFEST,TAPES,PUBLIC as GEOMETRY,PRIVATE as EVENTS,restore,events
from fede_historical_tapes import KIND,hashfile
from fede_2026_bound_context_review import digest
from fede_2026_ifvg import detect_fvgs
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_b2026_bracket_replay import Bar

PUBLIC=ROOT/"reports/fede_historical_context_section215_2026-12-10.json"
PRIVATE=ROOT/"data/derived/fede_full_session/historical_context_215.json"

def liquidity(bars,ev):
    """First intersecting penetration from inside, then first strict reclaim."""
    out=[]
    for r in ev:
        if r["kind"]!="pivot_confirmed":continue
        i=r["index"];side=r["side"];p=r["price"]
        j=next((j for j in range(i+1,len(bars)) if bars[j].low<=p<=bars[j].high
          and side*((bars[j].high if side==1 else bars[j].low)-p)>0
          and (side*(bars[j].open-p)<=0 or side*(bars[j-1].close-p)<=0)),None)
        k=next((k for k in range(j,len(bars)) if side*(bars[k].close-p)<0),None) if j is not None else None
        out.append(dict(ref=r["reference_index"],width=r["width"],side=side,price=p,
            confirmed=i,penetration=j,reclaim=k))
    return out

def zones(bars,sec,timeframes=(5,15)):
    """Aligned completed FVG candidates; default preserves historical schema."""
    if any(type(tf) is not int or tf not in (1,5,15,30) for tf in timeframes):raise ValueError("Unsupported POI cadence")
    out=[]
    for tf in timeframes:
        n=tf*60//sec;step=timedelta(seconds=sec)
        if bars and (bars[0].start.minute%tf or bars[0].start.second):
            raise ValueError("Unaligned higher cadence origin")
        agg=[]
        for i in range(0,len(bars)-n+1,n):
            seg=bars[i:i+n]
            agg.append(dict(open=seg[0].open,high=max(x.high for x in seg),low=min(x.low for x in seg),close=seg[-1].close))
        for g in detect_fvgs(agg):
            j=(g.created_index+1)*n-1
            touch=next((k for k in range(j+1,len(bars)) if bars[k].low<=g.upper and bars[k].high>=g.lower),None)
            invalid=next((k for k in range(j+1,len(bars)) if (bars[k].close<g.lower if g.direction==1 else bars[k].close>g.upper)),None)
            out.append(dict(tf=tf,formed=j,side=g.direction,lower=g.lower,upper=g.upper,
                overlap=touch,strict_beyond=invalid))
    return out

def snapshot(bars,cut,side,refs,pois):
    # cut is last completed bar; all future indices are redacted, not false.
    known=lambda i:i is not None and i<=cut
    liq=[{**r,"penetration":r["penetration"] if known(r["penetration"]) else None,
          "reclaim":r["reclaim"] if known(r["reclaim"]) else None}
         for r in refs if r["confirmed"]<=cut]
    relevant=[r for r in liq if r["side"]==-side and r["reclaim"] is not None]
    pz=[{**r,"overlap":r["overlap"] if known(r["overlap"]) else None,
         "strict_beyond":r["strict_beyond"] if known(r["strict_beyond"]) else None}
        for r in pois if r["formed"]<=cut]
    aligned=[r for r in pz if r["side"]==side and r["overlap"] is not None
             and r["strict_beyond"] is None]
    structures={}
    for width in (1,2):
        hi=[r for r in liq if r["width"]==width and r["side"]==1][-2:]
        lo=[r for r in liq if r["width"]==width and r["side"]==-1][-2:]
        state="insufficient"
        if len(hi)==len(lo)==2:
            dh=hi[1]["price"]-hi[0]["price"];dl=lo[1]["price"]-lo[0]["price"]
            state="higher_highs_lows" if dh>0 and dl>0 else "lower_highs_lows" if dh<0 and dl<0 else "mixed_or_equal"
        structures[str(width)]=dict(state=state,high_refs=[r["ref"] for r in hi],low_refs=[r["ref"] for r in lo])
    # Potential target levels are confirmed, not yet penetrated under this
    # particular comparator, ahead of cutoff close. No target selected.
    targets=[r for r in liq if r["side"]==side and r["penetration"] is None and side*(r["price"]-bars[cut].close)>0]
    return dict(liquidity_refs=liq,poi_refs=pz,structures=structures,
        reclaimed_opposite_refs=[(r["ref"],r["width"]) for r in relevant],
        prior_reclaim=any(r["reclaim"]<cut for r in relevant),
        same_bar_reclaim=any(r["reclaim"]==cut for r in relevant),
        contacted_aligned_poi_refs=[(r["tf"],r["formed"]) for r in aligned],
        prior_poi_contact=any(r["overlap"]<cut for r in aligned),
        same_bar_poi_contact=any(r["overlap"]==cut for r in aligned),
        target_refs=[(r["ref"],r["width"]) for r in targets])

def queue(t,sec,ev):
    bars=t.half if sec==30 else t.minute
    refs=liquidity(bars,ev);pois=zones(bars,sec)
    fvg={r["reference_index"]:r for r in ev if r["kind"]=="fvg_formed"}
    groups={}
    for r in ev:
        if r["kind"] not in ("ifvg_first_wick","ifvg_first_strict_close") or not t.start.isoformat()<=r["available_at"]<t.end.isoformat():continue
        k=(r["index"],r["reference_index"],r["side"])
        groups.setdefault(k,[]).append(r["kind"])
    result=[];contexts={}
    for (i,ref,side),policies in sorted(groups.items()):
        key=(i,side)
        if key not in contexts:contexts[key]=snapshot(bars,i,side,refs,pois)
        g=fvg[ref]
        ident=dict(day=t.day.isoformat(),session=t.session,seconds=sec,cut=(bars[i].start+timedelta(seconds=sec)).isoformat(),gap_index=ref,side=side)
        result.append(dict(identity=ident,record_id=digest(ident),comparators=sorted(policies),
            gap=g,context_sha256=digest(contexts[key]),context_key=str(i)+":"+str(side),
            candidate_models=list(("M1","M2") if sec==60 else ("M3",)),
            source_model=None,source_opportunity=None,review_state="abstain_or_review",
            unresolved_conditions={m:list(SHARED+SPECIFIC[m]) for m in (("M1","M2") if sec==60 else ("M3",))},
            execution_authorized=False))
    # independently recompute contexts from truncated input at representative cuts
    checked=0
    for i in sorted({i for i,_ in contexts})[::max(1,len({i for i,_ in contexts})//4)]:
        past=bars[:i+1];pev=events(past,sec);pl=liquidity(past,pev);pz=zones(past,sec)
        for side in (-1,1):
            if (i,side) in contexts:
                if snapshot(past,i,side,pl,pz)!=contexts[(i,side)]:raise ValueError("Future context leakage")
                checked+=1
    return result,{str(i)+":"+str(side):v for (i,side),v in contexts.items()},checked

def build():
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));g=json.loads(GEOMETRY.read_text(encoding="utf-8"))
    tapes=json.loads(TAPES.read_text(encoding="utf-8"));evs=json.loads(EVENTS.read_text(encoding="utf-8"))
    if digest(m["rows"])!=m["manifest_sha256"] or g["manifest_sha256"]!=m["manifest_sha256"] or g["source_assertions_added"] or g["execution_authorized"] or len(tapes)!=86 or len(evs)!=172 or len(m["rows"])!=86 or len(g["rows"])!=172:
        raise ValueError("Unexpected parent state")
    ix={(r["day"],r["session"],r["seconds"]):r for r in g["rows"]}
    ex={(r["day"],r["session"],r["seconds"]):r for r in evs}
    if len(ix)!=172 or set(ix)!=set(ex):raise ValueError("Duplicate or missing event identities")
    totals=Counter();rows=[];private=[];checked=0;ids=set()
    for tape,row in zip(tapes,m["rows"]):
        t=restore(tape,row)
        for sec in (30,60):
            k=(row["day"],row["session"],sec);r=ex[k]
            if r["kind"]!=KIND or digest(r["events"])!=ix[k]["event_sha256"]:raise ValueError("Event cache hash mismatch")
            packets,ctx,n=queue(t,sec,r["events"]);checked+=n
            c=Counter()
            for q in packets:
                if q["record_id"] in ids:raise ValueError("Duplicate record")
                ids.add(q["record_id"]);x=ctx[q["context_key"]]
                c["records"]+=1;c["both_comparators"]+=len(q["comparators"])==2
                c["prior_reclaim"]+=x["prior_reclaim"];c["same_bar_reclaim"]+=x["same_bar_reclaim"]
                c["prior_poi_contact"]+=x["prior_poi_contact"];c["same_bar_poi_contact"]+=x["same_bar_poi_contact"]
                c["prior_reclaim_and_prior_poi"]+=x["prior_reclaim"] and x["prior_poi_contact"]
                c["target_candidate"]+=bool(x["target_refs"])
                c["all_three_geometric_contexts"]+=x["prior_reclaim"] and x["prior_poi_contact"] and bool(x["target_refs"])
            totals.update(c);rows.append(dict(day=k[0],session=k[1],seconds=sec,counts=dict(c),packet_sha256=digest(packets)))
            private.append(dict(day=k[0],session=k[1],seconds=sec,packets=packets,contexts=ctx))
    return dict(kind=KIND,parent_geometry_sha256=hashfile(GEOMETRY),windows=86,cadence_windows=172,
        prefix_context_recomputations=checked,counts=dict(totals),rows=rows,source_selected_opportunities=0,
        source_assertions_added=0,execution_authorized=False,untouched_holdout=False,backtest_trades=0),private
if __name__=="__main__":
    r,p=build();PRIVATE.write_text(json.dumps(p,separators=(",",":"))+chr(10),encoding="utf-8")
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
