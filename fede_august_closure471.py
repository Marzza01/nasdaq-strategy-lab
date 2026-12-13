"""Consolidated closure register for August models; no new eligibility rule."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
from fede_2026_model_review_contract import SHARED,SPECIFIC,MODELS
from fede_m1_source_framework407 import FIELDS as M1,CAPTION_SHA
from fede_m2_dossier417 import FIELDS as M2
from fede_m3_dossier420 import FIELDS as M3
from fede_ifvg_version_scope import cues,window
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
DOC=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
MATRIX=DOC/"Fede_Methodology_Status_Matrix_v172_2026-12-13.md"
PUBLIC=ROOT/"reports/fede_august_closure_section471_2026-12-13.json"
REPORTS={
 "intake":("fede_validation_intake_section461_2026-12-13.json","7352621cb91ba38969811a469ffba23a8849f8690a19f4bcf949f31eb8862ce3"),
 "reaction":("fede_m1_poi_reaction_clock_section463_2026-12-13.json","b4d840454b73a18a2c22759a995611f18a1ec4fb00271a33761be220883bc79c"),
 "hierarchy1":("fede_m1_target_hierarchy_section467_2026-12-13.json","e4b4a97b1f7549b7cbbae2ef7445dd1fc6f18d31d1bb67f58195341aebc659a4"),
 "hierarchy2":("fede_m1_second_target_section468_2026-12-13.json","322aa6957b0bfb574a7ea4cba7747321d2d38a4a6ff8e3bd5a113f7a61822beb"),
 "intermediate":("fede_m2_intermediate_hierarchy_section469_2026-12-13.json","98094d1055f30fbf6285095dc911037c420c14ec95f1acf38d2c8c2e8f0a5ee3"),
 "precedence":("fede_august_precedence_clocks_section470_2026-12-13.json","eb1c300a7aa9a0305f7df57564bbc8bca1df09a653698c4cd5f501b21e3d9dbf")}
NEEDS={
 "liquidity_selection":"Identify exact level, native timeframe, availability and penetration/recovery threshold; distinguish equality.",
 "poi_reaction":"Identify exact zone boundaries and visit, favorable reaction and mitigation/invalidation clock.",
 "ifvg_invalidation":"Identify exact triplet and first accepted crossing, cadence and body/wick exception scope.",
 "target_selection":"Identify contextual destination, exact final reference and TP offset; separately identify intermediate management level.",
 "path_clarity":"Identify start/end of path, gap membership and active-zone rule; distinguish examples from universal requirements.",
 "htf_context_reviewed":"Identify higher-timeframe hierarchy, directional conflict handling and contextual destination without imposing historical rules.",
 "opening_manipulation":"Identify actual opening reference and order of sweep, POI and IFVG; distinguish probable window from veto.",
 "expansion":"Identify start/end and minimum displacement or discretionary evidence for expansion.",
 "pullback":"Identify chosen reaction POI and retracement boundary without fitting a fixed depth.",
 "continuation":"Identify exact confirmation and continuation objective before outcome; no future-result inference.",
 "retracement":"Identify native 30s trigger and untouched destination; demonstrate prior M1/M2 absence with contemporaneous evidence."}
MODULES={"M1":"fede_m1_integrated_review.py","M2":"fede_m2_sequence416.py","M3":"fede_m3_sequence419.py"}
def build():
    raw=(ROOT/"reports/_source_caption_temp/IzV6U0RjU7k.es.vtt").read_bytes()
    if sha256(raw).hexdigest()!=CAPTION_SHA:raise ValueError("Caption identity mismatch")
    c=cues(raw);refs={}
    for key,(name,h) in REPORTS.items():
        p=ROOT/"reports"/name;r=json.loads(p.read_text(encoding="utf-8"))
        if digest(r)!=h:raise ValueError("Report identity mismatch: "+key)
        refs[key]=dict(path="reports/"+name,sha256=h)
    rows=[]
    for model,fields in zip(MODELS,(M1,M2,M3)):
        if set(fields)!=set(SHARED+SPECIFIC[model]):raise ValueError("Condition inventory changed")
        for k in SHARED+SPECIFIC[model]:
            if model=="M1":_,spans,boundary=fields[k]
            else:boundary,spans=fields[k]
            ranges=[spans[i:i+2] for i in range(0,len(spans),2)]
            if any(len(t)!=2 or not window(c,*t).strip() for t in ranges):raise ValueError("Missing caption span")
            rows.append(dict(id=model+"."+k,model=model,condition=k,source_seconds=ranges,documentary_boundary=boundary,
                implementation=MODULES[model],implementation_sha256=sha256((ROOT/MODULES[model]).read_bytes()).hexdigest(),
                source_selector_certified=False,reviewer_case_state=None,required_evidence=NEEDS[k],
                gate="SOURCE_AND_DATA" if model=="M3" and k in ("ifvg_invalidation","retracement") else "SOURCE"))
    matrix=MATRIX.read_text(encoding="utf-8")
    components=[l.split("|")[1:3] for l in matrix.splitlines() if l.startswith("| ") and len(l.split("|"))==11 and not l.startswith("| Component")]
    statuses=Counter(x[1].strip() for x in components)
    if len(components)!=28 or len(rows)!=23:raise ValueError("Unexpected inventory")
    return dict(section=471,scope="August definitive profile only; historical and later profiles remain separate",
        matrix_sha256=sha256(MATRIX.read_bytes()).hexdigest(),matrix_counts=dict(statuses),source_caption_sha256=CAPTION_SHA,
        conditions=rows,report_refs=refs,shared_gates=[
            dict(id="G1",requirement="Source adjudication of model-specific selectors and contemporaneous precedence",depends_on=[],status="OPEN"),
            dict(id="G2",requirement="Authorized original subminute data, native clock, contract and coverage",depends_on=[],status="OPEN"),
            dict(id="G3",requirement="Freeze versioned rules, costs, stop and target selection; no fitting exposed examples",depends_on=["G1","G2"],status="BLOCKED"),
            dict(id="G4",requirement="Independent untouched archive admission and prospective evaluation",depends_on=["G3"],status="BLOCKED"),
            dict(id="G5",requirement="Independent execution/cost reconciliation and native integration acceptance",depends_on=["G1","G2"],status="BLOCKED")],
        source_model_certified=False,holdout_certified=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
if __name__=="__main__":
    r=build();write_new(PUBLIC,canonical(r).encode("utf-8"));print("COUNTS",r["matrix_counts"],Counter(x["model"] for x in r["conditions"]),"SHA",digest(r),flush=True)
