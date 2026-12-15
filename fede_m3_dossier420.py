"""August M3 dossiers: reuse the fixed-snapshot review storage protocol."""
import argparse
from functools import partial
from fede_october_dossier413 import OctoberStore,read_json,backup as base_backup,restore as base_restore,verify_archive as base_verify
from fede_m3_sequence419 import review,decode_request,catalog,CAPTION_SHA
from fede_2026_model_review_contract import SHARED,SPECIFIC
from fede_local_journal_store import canonical,digest
from fede_local_journal_backup import write_new

FORMAT="fede_august_m3_dossiers/v1"

def replay(q):
    from fede_dossier_volume_evidence import replay_with_volume
    from fede_dossier_contract_evidence import replay_with_contract
    return replay_with_contract(q,lambda raw:replay_with_volume(raw,_replay_prices))

def _replay_prices(q):
    if isinstance(q,dict) and "review_version" in q:
        from fede_m3_halfminute434 import replay as replay_v2
        return replay_v2(q)
    if not isinstance(q,dict) or set(q) not in ({"instrument","feed_id","review"},{"instrument","feed_id","review","economic_plan"}):raise ValueError("Explicit instrument and feed required")
    if q["instrument"] not in ("NQ","MNQ") or not isinstance(q["feed_id"],str) or not q["feed_id"].strip():raise ValueError("Invalid instrument or feed")
    r=decode_request(q["review"])
    if r["tape"] is not None and r["tape"]["feed_id"]!=q["feed_id"]:raise ValueError("Declared 30s feed differs from dossier feed")
    result=dict(instrument=q["instrument"],feed_id=q["feed_id"],sequence=review(**r),provider_authenticated=False)
    if "economic_plan" in q:
        from fede_m3_economic421 import compare
        result["economic"]=compare(q,result["sequence"],q["economic_plan"])
    return result

def revise(old,new):
    from fede_dossier_volume_evidence import check_revision
    check_revision(old,new)
    from fede_dossier_contract_evidence import check_revision as check_contract_revision
    check_contract_revision(old,new)
    if old.get("review_version")!=new.get("review_version"):raise ValueError("Review version changed")
    if any(old[k]!=new[k] for k in ("instrument","feed_id")):raise ValueError("Dossier identity changed")
    if "economic_plan" in old and old["economic_plan"]!=new.get("economic_plan"):raise ValueError("Economic plan changed")
    a,b=old["review"],new["review"]
    if any(a[k]!=b[k] for k in ("bars","cut","side","selection","tape")):raise ValueError("Decision snapshot changed; use new dossier")

class M3Store(OctoberStore):
    application_id=0x464D3352
    store_name="August M3"
    replay=staticmethod(replay)
    revise=staticmethod(revise)

backup=partial(base_backup,store_type=M3Store,format_id=FORMAT)
restore=partial(base_restore,store_type=M3Store,format_id=FORMAT)
verify_archive=partial(base_verify,store_type=M3Store,format_id=FORMAT)

FIELDS={
 "liquidity_selection":("Falla de desplazamiento ilustrada; distinguir penetracion, cierre y recuperacion por temporalidad.",[830,875]),
 "poi_reaction":("Reaccion a FVG; contacto por si solo no certifica la reaccion ni orden intrabar.",[830,895]),
 "ifvg_invalidation":("Invalidacion de FVG en recorrido; ejemplo en 30s, umbral y reloj de entrada no certificados.",[865,920]),
 "target_selection":("POI no alcanzado como destino; zona de destino no equivale al TP exacto.",[895,940]),
 "path_clarity":("FVG en el recorrido; no se traslada automaticamente selector M1 ni regla de octubre.",[865,895]),
 "htf_context_reviewed":("Analisis de temporalidades mayores y ejemplo de retroceso contrario al contexto global; jerarquia no certificada.",[785,835,920,940]),
 "retracement":("Retroceso cuando faltan oportunidades previas de manipulacion y continuacion; no inferir ausencia de M1/M2.",[710,785])}

def checklist(store,row_hash):
    row=next((r for r in store.history() if r["row_hash"]==row_hash),None)
    if row is None:raise ValueError("Unknown M3 revision")
    r=row["result"]["sequence"];q=row["request"]["review"]["context"];gate=r["manual_review"]
    states=gate["condition_states"]["M3"]
    if set(states)!=set(FIELDS) or set(states)!=set(SHARED+SPECIFIC["M3"]):raise ValueError("M3 checklist mismatch")
    t=r["trigger"]
    result=dict(format="fede_august_m3_checklist/v1",row_hash=row_hash,sequence_sha256=r["review_sha256"],
       source_video_id="IzV6U0RjU7k",source_caption_sha256=CAPTION_SHA,source_reports=catalog(),
       conditions=[dict(condition=k,documentary_boundary=FIELDS[k][0],source_video_seconds=FIELDS[k][1],
          reviewer_state=states[k],reviewer_evidence=q["conditions"].get("M3",{}).get(k),source_certified=False) for k in SHARED+SPECIFIC["M3"]],
       prior_opportunities={k:dict(state=gate["opportunities"][k],reviewer_evidence=q["opportunities"][k]) for k in ("M1","M2")},
       manual_blockers=gate["blockers"],geometry_blockers=r["geometry_review"]["blockers"],
       data=dict(trigger_present=t is not None,provenance=None if t is None else t["provenance"],
          minute_ohlc_reconciled=False if t is None else t["minute_ohlc_reconciled"],volume_reconciled=False,provider_authenticated=False),
       liquidity=r["liquidity"],reaction=r["reaction"],destination=r["destination"],
       source_trigger_selected=None,source_tp_selected=None,retrospective_review=True,source_model_certified=False,
       provider_authenticated=False,execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    if r["format"]=="fede_august_m3_sequence/v2":
        result["data"].update(reconciled_complete_minutes=t["reconciled_complete_minutes"],
            trailing_half_independently_reconciled=t["trailing_half_independently_reconciled"])
        result["completed_minute_cut"]=r["completed_minute_cut"]
    if "economic" in row["result"]:
        result["economic_review_sha256"]=row["result"]["economic"]["economic_sha256"]
        result["economic_blockers"]=row["result"]["economic"]["blockers"]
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
        with M3Store(a.database,create=a.action=="save") as s:
            if a.action=="save":r=s.save(read_json(a.request))
            elif a.action=="history":r=s.history()
            elif a.action=="checklist":
                r=checklist(s,a.row_hash);write_new(a.output,canonical(r).encode("utf-8"))
            else:r=s.export(a.row_hash,a.output)
    print(canonical(r))
if __name__=="__main__":main()
