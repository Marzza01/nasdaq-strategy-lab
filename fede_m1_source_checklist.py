"""Versioned, read-only source checklist for a replay-verified saved M1 review."""
import json
from pathlib import Path
from fede_2026_bound_context_review import digest
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_2026_asia_pm_candidates import ROOT
from fede_live_observer_store import canonical
from fede_local_journal_backup import write_new

REPORTS={
    "liquidity390":("fede_m1_liquidity_poi_review_section390_2026-12-12.json","4ab72ccc6153b4de172e7eb63e1dcab4b1326de3893feb8cb66eac1e33da0389"),
    "target391":("fede_m1_target_path_source_review_section391_2026-12-12.json","f6346d5b92cebe81912c100f4a79bc9061ed1f49e155a573409a1d95ef5ad5b5"),
    "ifvg388":("fede_m1_ifvg_source_review_section388_2026-12-12.json","19df49dd72ea453cdb6a744221044a90e3d074859cc952bcf1a0ee8d1075d603"),
    "visual402":("fede_m1_visual_zone_match_section402_2026-12-12.json","33ce2ee5fec2759c3aeef68ccf5d8ac6e1f519a8582971e964bde8176eb12cac"),
    "path403":("fede_m1_path_discrimination_section403_2026-12-12.json","5d4ec4cf69d0badae5794b778b4dbabf3ed082520d37730f366223b1397e11ff"),
    "bracket404":("fede_m1_bracket_source_boundary_section404_2026-12-12.json","bfc9092ccd07425bcbdfa5533847c2a1d5958cc0f596a3ae52b00581767a990f"),
    "htf392":("fede_m1_htf_source_review_section392_2026-12-12.json","1220334bdf6144ada114396fa993affb0ff2229e65c5f2e7e59d5e82fff601a8")}
# Retrospective teaching observations; never decision-time evidence.
FIELDS={
    "liquidity_selection":("Toma de liquidez","Falla de desplazamiento explicada; maximos manipulados en ejemplos M1.",
        "Identificar nivel y disponibilidad; distinguir penetracion, igualdad, cierre exterior y recuperacion; justificar TF.",[830,875,1160,1191],["liquidity390","path403"]),
    "poi_reaction":("Reaccion al POI","Reaccion a FVG ilustrada; zona 30m del 17 aproximada.",
        "Identificar zona y bordes, contacto, salida y reloj; resolver el orden dentro de vela.",[602,645,1160,1191],["liquidity390","visual402"]),
    "ifvg_invalidation":("Invalidacion IFVG","Invalidacion y entrada al cierre narradas; coincidencia visual fuerte del dia 20.",
        "Identificar triplete y primer cruce; separar mecha de cierre y justificar excepciones por version.",[1160,1191],["ifvg388","visual402","path403"]),
    "target_selection":("Objetivo claro","Objetivo ilustrado, herramienta de posicion ajustada; no ranking universal.",
        "Declarar objetivo final, intermedio si procede y diferencia entre linea y TP; justificar nivel y vigencia.",[602,645,1160,1191],["target391","bracket404"]),
    "path_clarity":("FVG en recorrido","Un FVG narrado; 18 de 27 comparadores condicionales coinciden en dos ejemplos.",
        "Delimitar inicio/fin del recorrido y pertenencia por triplete, formacion o disponibilidad; justificar zona activa.",[1160,1191],["path403"]),
    "htf_context_reviewed":("Contexto HTF","Contexto 15m, 1H, 4H y preferencia tendencial; sin jerarquia certificada.",
        "Aportar historial conocido al corte y justificar conflictos; no trasladar PDCC 2025.",[785,835,1145,1180],["htf392"]),
    "opening_manipulation":("Manipulacion de apertura","Manipulacion de apertura ilustrada; 09:30-10:00 probable, no veto fijo.",
        "Justificar referencia, contacto POI y secuencia disponible; distinguir reloj de apertura y reloj del IFVG.",[572,645,975,1000,1160,1191],["visual402","path403"])}
def catalog():
    refs={}
    for key,(name,h) in REPORTS.items():
        raw=json.loads((ROOT/"reports"/name).read_text(encoding="utf-8"))
        if digest(raw)!=h:raise ValueError("Source report digest mismatch: "+key)
        refs[key]=dict(path="reports/"+name,sha256=h)
    return refs

def from_store(store,row_hash,*,version=2):
    """History() validates the chain and replays saved inputs before projection."""
    matches=[r for r in store.history() if r["kind"]=="integrated_review" and r["row_hash"]==row_hash]
    if len(matches)!=1:raise ValueError("Saved integrated review not found")
    r=matches[0];p=r["result"];s=p["sections"];a=s["abstention"]
    if p["format"]!="fede_m1_integrated_review/v1" or set(p["source_conditions"])!=set(SHARED+SPECIFIC["M1"]) or set(FIELDS)!=set(p["source_conditions"]):
        raise ValueError("Review schema mismatch")
    if p["source_conditions"]!=a["source_condition_states"] or any(p[k] for k in ("source_model_certified","execution_authorized","trade_signal","backtest_trade","live_order")):
        raise ValueError("Unsupported source promotion")
    refs=catalog()
    rows=[]
    for key in SHARED+SPECIFIC["M1"]:
        label,obs,needed,spans,report_keys=FIELDS[key]
        rows.append(dict(condition=key,label=label,documentary_observation=obs,source_video_seconds=spans,
            report_refs=report_keys,required_case_evidence=needed,case_state=p["source_conditions"][key],
            reviewer_evidence=a["manual_condition_evidence"].get(key),independent_source_confirmation=False))
    out=dict(format="fede_m1_source_checklist/v1",source_video_id="IzV6U0RjU7k",source_caption_sha256="d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e",source_reports=refs,
        saved_review_row_hash=row_hash,review_sha256=p["review_sha256"],identity=p["identity"],conditions=rows,
        missing_declarations=a["missing_declarations"],geometry_diagnostics=a["geometry_diagnostics"],
        reported_review_blockers=a["reported_review_blockers"],reported_budget_status=a["reported_budget_status"],
        management=dict(risk_percent_range=["0.5","0.7"],frequency="one_per_day_or_one_per_session_if_both",
            be_scope="frequent_practice_explained_in_M2_not_automatic",fixed_stop_buffer_supported_for_tested_drawings=False,
            source_exact_be_price=None,source_partial_quantity=None,source_minimum_rr=None,
            source_reentry_after_be=None,report_ref="bracket404",
            objective_risk_declared=s["objective_risk"] is not None),
        status="manual_review_required",retrospective_evidence_only=True,source_model_certified=False,
        provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    if version==1:return dict(out,checklist_sha256=digest(out))
    if version not in (2,3):raise ValueError("Unknown checklist version")
    from fede_m1_source_framework407 import load_verified,REPORT_SHA
    framework=load_verified()
    legacy_hash=digest(out)
    out["format"]="fede_m1_source_checklist/v2"
    out["legacy_checklist_sha256"]=legacy_hash
    out["source_framework_sha256"]=REPORT_SHA
    out["source_framework_timing"]=framework["timing"]
    out["source_framework_fallback"]=framework["fallback"]
    for row in rows:
        role=framework["condition_roles"][row["condition"]]
        row["source_concept_role"]=role["role"]
        row["source_concept_boundary"]=role["boundary"]
        row["source_framework_seconds"]=role["caption_seconds"]
    if version==3:
        from fede_m1_original_case_dossier430 import teaching_evidence
        out["legacy_v2_checklist_sha256"]=digest(out)
        out["format"]="fede_m1_source_checklist/v3"
        out["original_teaching_evidence"]=teaching_evidence()
    return dict(out,checklist_sha256=digest(out))

def export(store,row_hash,path,*,version=2):
    result=from_store(store,row_hash,version=version)
    write_new(Path(path),canonical(result).encode("utf-8"))
    return result
