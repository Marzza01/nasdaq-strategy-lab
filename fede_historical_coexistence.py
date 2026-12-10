"""Cross-cadence observed chronology; geometry never adjudicates source precedence."""
from collections import Counter,defaultdict
from datetime import datetime,timedelta
import json
from fede_model_sequence import PUBLIC as SEQUENCE,CAP,CAP_HASH,inventory,features
from fede_historical_context import PUBLIC as CONTEXT,PRIVATE as CACHE
from fede_historical_geometry import ROOT,MANIFEST,TAPES,restore
from fede_historical_tapes import KIND,hashfile
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import MODELS,review

PUBLIC=ROOT/"reports/fede_historical_coexistence_section218_2026-12-10.json"
M1_KEYS=tuple(f"m1_two_preopen_levels_{n}m_contact" for n in (5,15,30))
M2_KEYS=tuple(f"m2_tf{tf}_w{w}_sequence" for tf in (5,15) for w in (1,2))
M3_KEYS=tuple(f"m3_tf{tf}_w{w}_retracement_context" for tf in (5,15) for w in (1,2))
POLICIES=("ifvg_first_wick","ifvg_first_strict_close")

def proxies(f,sec):
    groups={"M1":M1_KEYS,"M2":M2_KEYS} if sec==60 else {"M3":M3_KEYS} if sec==30 else None
    if groups is None:raise ValueError("Invalid cadence")
    return {m:tuple(k for k in keys if f[k]) for m,keys in groups.items() if any(f[k] for k in keys)}

def chronology(records,policy):
    if policy not in POLICIES:raise ValueError("Unknown comparator")
    grouped=defaultdict(set);first={};count=Counter();same_side=0;opposed=0
    for r in records:
        if policy not in r["comparators"]:continue
        for m in r["proxies"]:
            grouped[r["cut"]].add((m,r["side"]))
            count[m]+=1
    for cut,items in sorted(grouped.items()):
        for m,_ in items:first.setdefault(m,cut)
        models={m for m,_ in items}
        if len(models)>1:
            same_side+=any(len({m for m,s in items if s==side})>1 for side in (-1,1))
            opposed+=any(a!=b and sa!=sb for a,sa in items for b,sb in items)
    earliest=min(first.values(),default=None)
    return dict(first_models=sorted(m for m,t in first.items() if t==earliest),
        first_cut_by_model=first,record_counts=dict(count),distinct_proxy_cuts=len(grouped),
        multi_model_same_cut=sum(len({m for m,_ in v})>1 for v in grouped.values()),
        same_side_multi_model_cuts=same_side,opposite_side_multi_model_cuts=opposed,
        all_three_present=len(first)==3,
        m3_before_any_m1_m2=bool("M3" in first and any(m in first for m in ("M1","M2")) and all(first["M3"]<first[m] for m in ("M1","M2") if m in first)))

def build():
    if hashfile(CAP)!=CAP_HASH:raise ValueError("Caption changed")
    seq=json.loads(SEQUENCE.read_text(encoding="utf-8"));ctx=json.loads(CONTEXT.read_text(encoding="utf-8"))
    man=json.loads(MANIFEST.read_text(encoding="utf-8"))
    tapes=json.loads(TAPES.read_text(encoding="utf-8"));cache=json.loads(CACHE.read_text(encoding="utf-8"))
    if seq["parent_sha256"]!=hashfile(CONTEXT) or seq["caption_sha256"]!=CAP_HASH or seq["source_filter_selected"] is not None or any(r["execution_authorized"] or r["source_assertions_added"] for r in (seq,ctx)) or digest(man["rows"])!=man["manifest_sha256"] or len(tapes)!=len(man["rows"]) or len(tapes)!=86:raise ValueError("Parent state")
    def index(rows):
        d={(r["day"],r["session"],r["seconds"]):r for r in rows}
        if len(d)!=len(rows) or len(d)!=172:raise ValueError("Cadence identity mismatch")
        return d
    sx,cx,px=map(index,(seq["rows"],ctx["rows"],cache))
    if set(sx)!=set(cx) or set(sx)!=set(px):raise ValueError("Cadence cohort mismatch")
    rows=[];tot={p:Counter() for p in POLICIES};seen=set();blockers=Counter();changes=0
    for tape,row in zip(tapes,man["rows"]):
        t=restore(tape,row);records=[]
        for sec,bars in ((30,t.half),(60,t.minute)):
            key=(row["day"],row["session"],sec);w=px[key]
            if digest(w["packets"])!=cx[key]["packet_sha256"]:raise ValueError("Packet digest mismatch")
            piv,gaps=inventory(bars,sec);computed=[]
            for q in w["packets"]:
                ident=q["identity"];i,side=map(int,q["context_key"].split(":"));x=w["contexts"][q["context_key"]]
                if digest(x)!=q["context_sha256"] or digest(ident)!=q["record_id"] or q["record_id"] in seen or q["source_model"] is not None or q["source_opportunity"] is not None or q["execution_authorized"]:raise ValueError("Packet state")
                cut=bars[i].start+timedelta(seconds=sec)
                if (ident["day"],ident["session"],ident["seconds"])!=key or ident["side"]!=side or ident["cut"]!=cut.isoformat():raise ValueError("Clock mismatch")
                seen.add(q["record_id"]);f=features(bars,sec,120*60//sec,i,side,x,piv,gaps)
                computed.append([q["record_id"],f])
                # No source decision, session suitability or coverage assertion inferred.
                r=review(decision=cut,opportunities=dict.fromkeys(MODELS),trade_taken=None,
                    day_suitable=None,conditions={},trigger_seconds=sec,coverage=None)
                if r["status"]!="abstain_or_review" or r["candidate_for_review"] is not None or r["execution_authorized"]:raise ValueError("Unexpected promotion")
                if r["ny_calendar_date"]!=row["day"] or r["source_window"]!=("ny_am_0930_1100" if t.session=="NY_AM" else "asia_pm_2000_2130"):raise ValueError("Session mismatch")
                blockers.update(r["blockers"])
                records.append(dict(cut=cut.isoformat(),side=side,comparators=q["comparators"],proxies=proxies(f,sec)))
            if digest(computed)!=sx[key]["feature_sha256"]:raise ValueError("Sequence feature mismatch")
        stats={p:chronology(records,p) for p in POLICIES}
        changes+=stats[POLICIES[0]]["first_models"]!=stats[POLICIES[1]]["first_models"]
        for p,s in stats.items():
            c=tot[p];c["windows"]+=1;c["any_proxy"]+=bool(s["first_models"])
            c["multi_model_windows"]+=len(s["first_cut_by_model"])>1
            c["all_three_windows"]+=s["all_three_present"];c["m3_earlier_windows"]+=s["m3_before_any_m1_m2"]
            c["windows_with_same_cut"]+=s["multi_model_same_cut"]>0
            for k in ("distinct_proxy_cuts","multi_model_same_cut","same_side_multi_model_cuts","opposite_side_multi_model_cuts"):c[k]+=s[k]
            for m in MODELS:c["windows_with_"+m]+=m in s["first_cut_by_model"]
        rows.append(dict(day=row["day"],session=row["session"],stats=stats))
    if len(seen)!=6351:raise ValueError("Record count mismatch")
    return dict(kind=KIND,parent_sequence_sha256=hashfile(SEQUENCE),windows=len(rows),reviewed_records=len(seen),
        all_records_abstain=True,blocker_counts=dict(blockers),counts_by_comparator={p:dict(c) for p,c in tot.items()},
        first_model_set_differs_windows=changes,rows=rows,
        configuration_policy="union of previously declared alternatives, not a selected filter",
        first_observation_is_not_opportunity_or_persistence=True,source_filter_selected=None,
        source_assertions_added=0,source_selected_opportunities=0,execution_authorized=False,untouched_holdout=False,backtest_trades=0)

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
