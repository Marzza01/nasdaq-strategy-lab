"""Compare within-session and observed-bucket pivot neighborhoods, not source bias."""
from datetime import datetime
from hashlib import sha256
from collections import Counter
import json
from fede_2026_expanded_htf_context import PUBLIC as PARENT,segments,buckets,TFS
from fede_2026_asia_pm_candidates import ROOT,DATA,MIN,load

PUBLIC=ROOT/"reports/fede_2026_htf_session_continuity_2026-12-10.json"
CAPTION_SHA="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e"

def inspect(parts,tf,width,anchor,cut,allow_cross):
    if width not in (1,2) or type(allow_cross) is not bool or cut.utcoffset() is None:
        raise ValueError("Invalid comparison settings")
    observed=[(b,j) for j,part in enumerate(parts) for b in buckets(part,tf,anchor)]
    if any(b["timestamp"]+tf*MIN>cut for b,j in observed):
        raise ValueError("Future bucket")
    if any(a["timestamp"]+tf*MIN>b["timestamp"] for (a,i),(b,j) in zip(observed,observed[1:])):
        raise ValueError("Overlapping or unordered buckets")
    refs=[]
    for i in range(width,len(observed)-width):
        b,j=observed[i]
        neighbors=observed[i-width:i]+observed[i+1:i+width+1]
        cross=any(k!=j for x,k in neighbors)
        if cross and not allow_cross:continue
        for side,field in ((1,"high"),(-1,"low")):
            if all(side*(b[field]-x[field])>0 for x,k in neighbors):
                refs.append((side,b[field],b["timestamp"],neighbors[-1][0]["timestamp"]+tf*MIN,cross))
    highs=[r for r in refs if r[0]==1]; lows=[r for r in refs if r[0]==-1]
    state="insufficient"
    if len(highs)>=2 and len(lows)>=2:
        dh=highs[-1][1]-highs[-2][1];dl=lows[-1][1]-lows[-2][1]
        state="higher_highs_lows" if dh>0 and dl>0 else "lower_highs_lows" if dh<0 and dl<0 else "mixed_or_equal"
    latest=highs[-2:]+lows[-2:]
    return {"state":state,"completed_buckets":len(observed),"confirmed_highs":len(highs),"confirmed_lows":len(lows),
        "cross_session_pivots":sum(r[4] for r in refs),
        "latest_pair_uses_cross_session_pivot":any(r[4] for r in latest),
        "latest_high_pair_available":[r[3].isoformat() for r in highs[-2:]],
        "latest_low_pair_available":[r[3].isoformat() for r in lows[-2:]],
        "latest_high_pair_origins":[r[2].isoformat() for r in highs[-2:]],
        "latest_low_pair_origins":[r[2].isoformat() for r in lows[-2:]]}

def build():
    raw=PARENT.read_bytes();p=json.loads(raw.decode("utf-8-sig"))
    if p["source_id"]!="IzV6U0RjU7k" or p["source_assertions_added"] or p["execution_authorized"]:raise ValueError("Unresolved parent required")
    out=[];cache={}
    for sym in ("NQ","MNQ"):
        path=DATA.with_name(sym+"_1m_sample.csv")
        if sha256(path.read_bytes()).hexdigest()!=p["input_hashes"][sym]:raise ValueError("Input hash mismatch")
        data=load(path)
        for r in p["records"]:
            if r["instrument"]!=sym:continue
            if r["source_htf_bias"] is not None or r["source_alignment"] is not None:raise ValueError("Unexpected source promotion")
            cut=datetime.fromisoformat(r["observed_at"]);key=(sym,cut)
            if key not in cache:
                parts=segments(data,cut); variants={}
                for tf in TFS:
                    for w in (1,2):
                        for a in ("session18","civil00"):
                            k=f"{tf}m_w{w}_{a}"
                            base=inspect(parts,tf,w,a,cut,False)
                            if any(base[f]!=r["variants"][k][f] for f in base if f not in ("cross_session_pivots","latest_pair_uses_cross_session_pivot")):
                                raise ValueError("Within-session baseline mismatch")
                            cross=inspect(parts,tf,w,a,cut,True)
                            variants[k]={"within_state":base["state"],"across":cross,
                                "state_changed":base["state"]!=cross["state"],
                                "coverage_recovered":base["state"]=="insufficient" and cross["state"]!="insufficient"}
                cache[key]=variants
            v=cache[key];four=[v[k]["across"]["state"] for k in v if k.startswith("240m_")]
            out.append({"id":r["id"],"instrument":sym,"observed_at":r["observed_at"],"variants":v,
                "four_hour_all_sufficient":all(s!="insufficient" for s in four),
                "four_hour_all_same":len(set(four))==1 and four[0]!="insufficient",
                "source_anchor":None,"source_pivot_width":None,"source_session_neighbor_policy":None,
                "source_htf_bias":None,"execution_authorized":False})
    if len(out)!=len(p["records"]) or len({r["id"] for r in out})!=len(out):raise ValueError("Record identity mismatch")
    return {"source_id":"IzV6U0RjU7k","parent_sha256":sha256(raw).hexdigest(),"input_hashes":p["input_hashes"],
        "caption_sha256_reviewed":CAPTION_SHA,"caption_windows_seconds":[[824,838],[974,986]],
        "records":out,"unique_instrument_cutoffs":len(cache),"source_assertions_added":0,"execution_authorized":False,"signals":0,"backtest_trades":0,
        "scope":"Observed complete buckets only; adjacent observed buckets may span session seams in alternative pivot neighborhoods. No synthetic or partial buckets, no inferred source chart settings. Caption hash and windows reviewed separately; no independent audio/visual verification."}
if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
