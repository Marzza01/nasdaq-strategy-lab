"""Independent August M2 dossiers using the existing verified storage protocol."""
import argparse
from functools import partial
from fede_october_dossier413 import OctoberStore,read_json,backup as base_backup,restore as base_restore,verify_archive as base_verify
from fede_m2_sequence416 import review,decode_request,catalog,CAPTION_SHA
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new

FORMAT="fede_august_m2_dossiers/v1"

def replay(q):
    from fede_dossier_volume_evidence import replay_with_volume
    from fede_dossier_contract_evidence import replay_with_contract
    return replay_with_contract(q,lambda raw:replay_with_volume(raw,_replay_prices))

def _replay_prices(q):
    if not isinstance(q,dict) or set(q) not in ({"instrument","feed_id","review"},{"instrument","feed_id","review","economic_plan"}):raise ValueError("Explicit instrument and feed required")
    if q["instrument"] not in ("NQ","MNQ") or not isinstance(q["feed_id"],str) or not q["feed_id"].strip():raise ValueError("Invalid instrument or feed")
    result=dict(instrument=q["instrument"],feed_id=q["feed_id"],sequence=review(**decode_request(q["review"])),provider_authenticated=False)
    if "economic_plan" in q:
        from fede_m2_economic418 import compare
        result["economic"]=compare(q,result["sequence"],q["economic_plan"])
    return result

def revise(old,new):
    from fede_dossier_volume_evidence import check_revision
    check_revision(old,new)
    from fede_dossier_contract_evidence import check_revision as check_contract_revision
    check_contract_revision(old,new)
    # A dossier is a fixed decision-time snapshot; new cutoffs/geometry use another ID.
    if any(old[k]!=new[k] for k in ("instrument","feed_id")):raise ValueError("Dossier identity changed")
    if "economic_plan" in old and old["economic_plan"]!=new.get("economic_plan"):raise ValueError("Economic plan changed")
    a,b=old["review"],new["review"]
    if any(a[k]!=b[k] for k in ("bars","cut","side","selection")):raise ValueError("Decision snapshot changed")

class M2Store(OctoberStore):
    application_id=0x464D3252
    store_name="August M2"
    replay=staticmethod(replay)
    revise=staticmethod(revise)

backup=partial(base_backup,store_type=M2Store,format_id=FORMAT)
restore=partial(base_restore,store_type=M2Store,format_id=FORMAT)
verify_archive=partial(base_verify,store_type=M2Store,format_id=FORMAT)

FIELDS={
 "liquidity_selection":("Referencia de liquidez y disponibilidad; no exige inferir una manipulacion de apertura.",[640,713]),
 "poi_reaction":("Punto de interes ilustrado con FVG 5m; bordes y orden intrabar no certificados.",[1030,1060]),
 "ifvg_invalidation":("IFVG 1m; dibujo precede al cierre visible posterior. Umbral exacto abierto.",[1050,1080]),
 "target_selection":("Objetivo final e intermedio; no ranking universal.",[1030,1100]),
 "path_clarity":("Un FVG en el recorrido narrado; ancla no certificada.",[1050,1075]),
 "htf_context_reviewed":("Contexto tendencial general; jerarquia no certificada.",[1145,1180]),
 "expansion":("Expansion en apertura; ancla y umbral no certificados.",[678,713]),
 "pullback":("Retroceso hacia POI; profundidad no universal.",[678,713,1030,1060]),
 "continuation":("Continuacion hacia objetivo; no inferir resultado futuro.",[678,713,1050,1080])}

def checklist(store,row_hash):
    row=next((r for r in store.history() if r["row_hash"]==row_hash),None)
    if row is None:raise ValueError("Unknown M2 revision")
    r=row["result"]["sequence"];q=row["request"]["review"]["context"];gate=r["manual_review"]
    states=gate["condition_states"]["M2"]
    if set(states)!=set(FIELDS) or set(states)!=set(SHARED+SPECIFIC["M2"]):raise ValueError("M2 checklist mismatch")
    result=dict(format="fede_august_m2_checklist/v1",row_hash=row_hash,sequence_sha256=r["review_sha256"],
       source_video_id="IzV6U0RjU7k",source_caption_sha256=CAPTION_SHA,source_reports=catalog(),
       conditions=[dict(condition=k,documentary_boundary=FIELDS[k][0],source_video_seconds=FIELDS[k][1],
          reviewer_state=states[k],reviewer_evidence=q["conditions"].get("M2",{}).get(k),source_certified=False) for k in SHARED+SPECIFIC["M2"]],
       prior_M1=gate["opportunities"]["M1"],prior_M1_evidence=q["opportunities"]["M1"],
       manual_blockers=gate["blockers"],geometry_blockers=r["geometry_review"]["blockers"],
       objective_diagnostics=r["objectives"],retrospective_review=True,source_model_certified=False,
       provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,checklist_sha256=digest(result))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--database",required=True)
    sub=p.add_subparsers(dest="action",required=True)
    s=sub.add_parser("save");s.add_argument("--request",required=True)
    sub.add_parser("history")
    for name in ("export","checklist"):
        s=sub.add_parser(name);s.add_argument("--row-hash",required=True);s.add_argument("--output",required=True)
    s=sub.add_parser("backup");s.add_argument("--output",required=True)
    s=sub.add_parser("restore");s.add_argument("--archive",required=True)
    a=p.parse_args()
    if a.action=="backup":r=backup(a.database,a.output)
    elif a.action=="restore":r=restore(a.archive,a.database)
    else:
        with M2Store(a.database,create=a.action=="save") as s:
            if a.action=="save":r=s.save(read_json(a.request))
            elif a.action=="history":r=s.history()
            elif a.action=="checklist":
                r=checklist(s,a.row_hash);write_new(a.output,canonical(r).encode("utf-8"))
            else:r=s.export(a.row_hash,a.output)
    print(canonical(r))
if __name__=="__main__":main()
