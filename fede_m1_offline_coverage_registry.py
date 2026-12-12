"""Reconcile exposed archive coverage, keeping diagnostics and replay separate."""
from collections import Counter
from hashlib import sha256
from datetime import date
import json
from fede_m1_offline_cohort import ROOT,MANIFEST,COVERAGE,DATA,FLAGS,calendar,summary
from fede_m1_offline_bracket import V2_MODES,V1_MODES
from fede_2026_bound_context_review import digest

PUBLIC=ROOT/"reports/fede_m1_coverage_registry_section332_2026-12-11.json"
REPORTS=(
    (317,"fede_m1_offline_cohort","v1"),
    (319,"fede_m1_offline_cohort_v2","v2"),
    (320,"fede_m1_opening_diagnostic","diagnostic"),
    (320,"fede_m1_opening_followup","v2"),
    (321,"fede_m1_offline_cohort_extension","v2"),
    (324,"fede_m1_offline_cohort_journal","v2"),
    (326,"fede_m1_offline_lookback","matched"),
    (327,"fede_m1_offline_lookback","matched"),
    (329,"fede_m1_offline_lookback","matched"),
    (330,"fede_m1_offline_lookback","matched"),
)

def key(w):return w["day"],w["session"]

def register(rows,entries):
    registry={}
    for w in rows:
        k=key(w)
        if k in registry:raise ValueError("Duplicate manifest window")
        registry[k]=dict(day=k[0],session=k[1],start=w["start"],calendar_eligible=calendar(date.fromisoformat(k[0]),k[1],"MNQZ2026")["calendar_permits_observation"],observations=None,evidence={})
    trades={};decisions=Counter()
    for label,kind,days,windows in entries:
        for w in windows:
            k=key(w)
            if k not in registry:raise ValueError("Window outside manifest")
            row=registry[k];tag=f"{kind}_{days}"
            if tag in row["evidence"]:raise ValueError("Duplicate evaluation configuration")
            row["evidence"][tag]=dict(report=label,status=w["status"])
            if w["status"]!="complete":continue
            count=w["counts"]["all_candidates"] if kind=="diagnostic" else w["common"]["candidates"]
            if row["observations"] is not None and count!=row["observations"]:raise ValueError("Candidate count mismatch")
            row["observations"]=count
            if kind=="diagnostic":continue
            cuts=[r["cut"] for r in w["review_hashes"]]
            if cuts!=sorted(set(cuts)):raise ValueError("Duplicate or unordered decision cuts")
            for mode in V2_MODES:
                if sum(w["counts"][mode].values())!=len(cuts):raise ValueError("Decision count mismatch")
                fills=w["fills"][mode]
                if len(fills)!=w["counts"][mode].get("offline_bracket_scenario",0):raise ValueError("Fill count mismatch")
                if any(f["cut"] not in cuts for f in fills):raise ValueError("Fill outside decision coverage")
                group=f"{tag}_{mode}"
                decisions[group]+=len(cuts)
                for f in fills:
                    tid=(group,*k,f["cut"])
                    if tid in trades:raise ValueError("Duplicate position")
                    trades[tid]=f
    ordered=sorted(registry.values(),key=lambda w:w["start"])
    studied=[w for w in ordered if w["observations"] is not None]
    def complete(w,tag):return w["evidence"].get(tag,{}).get("status")=="complete"
    v2=[w for w in studied if complete(w,"v2_5")]
    matched=[w for w in v2 if complete(w,"v2_10")]
    last=max((w["start"] for w in studied),default="")
    missing=[w for w in ordered if w["observations"] is None]
    configs={}
    for group,n in sorted(decisions.items()):
        ts=[dict(day=k[1],session=k[2],**v) for k,v in sorted(trades.items(),key=lambda x:x[0][3]) if k[0]==group]
        configs[group]=dict(decisions=n,**summary([t["net_usd"] for t in ts]),fills=ts)
    return dict(manifest_windows=len(ordered),studied_windows=len(studied),candidate_observations=sum(w["observations"] for w in studied),
        v2_five_day_complete_windows=len(v2),v2_matched_complete_windows=len(matched),
        diagnostic_only_windows=sum(not complete(w,"v2_5") and complete(w,"diagnostic_5") for w in studied),
        unstudied_windows=len(missing),unstudied_earlier_windows=[dict(day=w["day"],session=w["session"],calendar_eligible=w["calendar_eligible"]) for w in missing if w["start"]<last],
        calendar_eligible_unstudied_windows=sum(w["calendar_eligible"] for w in missing),
        configurations=configs,windows=ordered)

def upgrade_proof(r,entries):
    """Verify exact original five-day window records before registering ten days only."""
    previous={}
    for label,kind,days,windows in entries:
        if kind=="v2" and days==5:
            for w in windows:
                if key(w) in previous:raise ValueError("Duplicate original five-day window")
                previous[key(w)]=(label,w)
    already={key(w) for _,kind,days,windows in entries if kind=="v2" and days==10 for w in windows}
    proof=[];seen=set()
    for a,b in zip(r["windows"]["5"],r["windows"]["10"],strict=True):
        k=key(a)
        if k in seen or k in already or k not in previous or key(b)!=k:
            raise ValueError("Invalid HTF upgrade window")
        seen.add(k)
        label,old=previous[k]
        if a["status"]!=b["status"] or a["status"]!="complete" or old!=a:
            raise ValueError("Original five-day replay mismatch: "+str(k))
        if a["bars"]!=b["bars"] or a["common"]!=b["common"] or [x["cut"] for x in a["review_hashes"]]!=[x["cut"] for x in b["review_hashes"]]:
            raise ValueError("Upgrade geometry mismatch")
        if a["history_sha256"]==b["history_sha256"] or a["history_minutes"]>=b["history_minutes"]:
            raise ValueError("Upgrade history mismatch")
        proof.append(dict(day=k[0],session=k[1],original_report=label,original_window_sha256=digest(old),decision_cuts=len(a["review_hashes"]),exact_window=True))
    if len(proof)!=r["matched_complete_windows"] or not proof:raise ValueError("Upgrade coverage mismatch")
    return proof

def build(*,reports=REPORTS):
    m=json.loads(MANIFEST.read_text(encoding="utf-8"));cov=COVERAGE.read_bytes();baseline=sha256(DATA.read_bytes()).hexdigest()
    if digest(m["rows"])!=m["manifest_sha256"] or sha256(cov).hexdigest()!=m["coverage_sha256"] or baseline!=json.loads(cov)["baseline_sha256"]:
        raise ValueError("Archive identity mismatch")
    entries=[];sources=[];diagnostic=None;terms=None
    for section,stem,kind in reports:
        p=ROOT/f"reports/{stem}_section{section}_2026-12-11.json"
        r=json.loads(p.read_text(encoding="utf-8"))
        if "spec" in r:
            if r["spec_sha256"]!=digest(r["spec"]) or (r["manifest_sha256"],r["baseline_sha256"])!=(m["manifest_sha256"],baseline):raise ValueError("Report identity mismatch")
            spec=r["spec"]
            if kind=="diagnostic":diagnostic=r
            else:
                if spec["modes"]!=(V1_MODES if kind=="v1" else V2_MODES):raise ValueError("Mode identity mismatch")
                t=(spec["economics"],spec["budget_mode"])
                if terms is None:terms=t
                if t!=terms:raise ValueError("Economics mismatch")
        else:
            if diagnostic is None or r["diagnostic_sha256"]!=digest(diagnostic) or r["modes"]!=V2_MODES or (r["economics"],r["budget_mode"])!=terms:
                raise ValueError("Conditional replay binding mismatch")
        if any(r.get(k) is not False for k in FLAGS):raise ValueError("Unexpected authorization")
        label=p.name;sources.append(dict(report=label,sha256=digest(r)))
        if kind=="matched_upgrade":
            if r["spec"].get("prior_evidence_scope")!="v2_five_only" or r["spec"]["lookbacks"]!=[5,10] or r["original_five_day_proof"]!=upgrade_proof(r,entries):
                raise ValueError("HTF upgrade proof mismatch")
            entries.append((label,"v2",10,r["windows"]["10"]))
        elif kind=="matched":
            for days in (5,10):entries.append((label,"v2",days,r["windows"][str(days)]))
        else:entries.append((label,kind,5,r["windows"]))
    result=register(m["rows"],entries)
    if sha256(DATA.read_bytes()).hexdigest()!=baseline:raise ValueError("Archive changed")
    return dict(version="M1_COVERAGE_REGISTRY_332",manifest_sha256=m["manifest_sha256"],baseline_sha256=baseline,
        source_reports=sources,economics=terms[0],budget_mode=terms[1],**result,independent_evaluation=False,**FLAGS)

if __name__=="__main__":
    r=build();PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({k:v for k,v in r.items() if k not in ("windows","source_reports")},indent=2),flush=True)
