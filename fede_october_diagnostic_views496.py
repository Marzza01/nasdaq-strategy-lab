"""Section 496: derived, independently exportable diagnostics for existing October dossiers."""
from pathlib import Path
import json
from fede_october_full_context459 import review as full_review, FullContextStore, fixture
from fede_october_dossier413 import COLUMNS
from fede_october_management_reference_audit495 import audit, OUT as PARENT
from fede_october_management_lot_reconciliation494 import review as lot_review
from fede_local_journal_store import canonical, digest
from fede_local_journal_backup import write_new
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_october_diagnostic_views_section496_2026-12-13.json'
MODES=('Riesgo por lotes','Referencias de gestion')

def derive(row):
    if not isinstance(row,dict) or set(row)!=set(COLUMNS):raise ValueError('Exact parent dossier row required')
    if digest({k:v for k,v in row.items() if k!='row_hash'})!=row['row_hash']:raise ValueError('Parent row hash mismatch')
    original=full_review(row['request'])
    if original!=row['result']:raise ValueError('Parent review replay mismatch')
    q=row['request']['campaign']
    lot=lot_review(q['management']); refs=audit(q)
    bound=original['consolidated']['bound']
    if lot['legacy_review_sha256']!=bound['accounting']['review_sha256'] or refs['bound_review_sha256']!=bound['review_sha256'] or refs['lot_review_sha256']!=lot['review_sha256']:
        raise ValueError('Diagnostic parent mismatch')
    result=dict(format='fede_october_dossier_diagnostics/v1',parent_row_hash=row['row_hash'],
        parent_review_sha256=original['review_sha256'],dossier_id=row['dossier_id'],revision=row['revision'],
        lot_accounting=lot,reference_audit=refs,diagnostic_only=True,source_model_certified=False,
        execution_authorized=False,trade_signal=False,backtest_trade=False,live_order=False)
    return dict(result,diagnostic_sha256=digest(result))
def verify(row,result):
    if derive(row)!=result:raise ValueError('Diagnostic export replay mismatch')
    return True
def export(row,path):
    r=derive(row);write_new(path,canonical(r).encode('utf-8'));return r
def section(r,mode):
    common=dict(parent_row_hash=r['parent_row_hash'],revision=r['revision'],
        diagnostic_sha256=r['diagnostic_sha256'],certificacion_fuente=False,ejecucion_autorizada=False)
    if mode==MODES[0]:
        a=r['lot_accounting']
        return dict(common,exposicion_maxima_por_evento_usd=a['legacy_peak_usd_exact'],
            exposicion_maxima_por_lote_usd=a['lot_peak_usd_exact'],
            presupuesto_diario_por_evento=a['legacy_within_daily_budget'],
            presupuesto_diario_por_lote=a['lot_within_daily_budget'],
            conciliacion=a['timeline'])
    if mode==MODES[1]:
        a=r['reference_audit']
        return dict(common,acciones_con_alertas=a['flagged_actions'],acciones=a['actions'],
            caducidad_ifvg_certificada=False,nota='Sin alertas no equivale a certificacion metodologica.')
    raise ValueError('Unknown diagnostic view')
def synthetic_row():
    q=fixture();r=full_review(q)
    row=dict(seq=1,dossier_id='synthetic',revision=1,written_at='2026-12-13T00:00:00+00:00',previous_hash=None,request=q,result=r)
    return dict(row,row_hash=digest(row))
def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=495:raise ValueError('Parent changed')
    r=derive(synthetic_row())
    return dict(section=496,parent_sha256=digest(p),synthetic=True,views=list(MODES),
        synthetic_diagnostic_sha256=r['diagnostic_sha256'],
        synthetic_actions=len(r['reference_audit']['actions']),
        independent_export=True,existing_store_format_unchanged=True,
        source_model_certified=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(r,flush=True)
