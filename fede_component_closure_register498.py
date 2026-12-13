"""Section 498: explicit component closure register, not a certification score."""
from pathlib import Path
from collections import Counter
import hashlib,json
ROOT=Path(__file__).resolve().parent
DOC=ROOT/'Fede/Research_Package_v14/Docs Modelo de Fede'
MATRIX=DOC/'Fede_Methodology_Status_Matrix_v199_2026-12-13.md'
OUT=ROOT/'reports/fede_component_closure_register_section498_2026-12-13.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# Ordered against the existing 28-row matrix; retain original overall status.
SPECS=[
 ('Horario','local_review','fede_2026_source_schedule.py','test_fede_live_market_calendar.py','Native session/receipt and budget reconciliation'),
 ('Geometr','comparison','fede_2026_ifvg.py','test_fede_2026_october_profile.py','Exact body/wick and IFVG threshold by profile'),
 ('Liquidez','comparison','fede_b2026_liquidity_hierarchy_inventory.py','test_fede_b2026_liquidity_hierarchy_inventory.py','Source external/internal swing selection'),
 ('Swings','comparison','fede_htf_swing_review.py','test_fede_protected_swing_closure489.py','Protected endpoint and break selector'),
 ('HTF','comparison','fede_daily_bias_2025.py','test_fede_definitive_2026_daily_bias_coverage.py','2026 HTF bias and hierarchy'),
 ('SMT','comparison','fede_protected_swing_pair_lifecycle479.py','test_fede_protected_swing_pair_lifecycle479.py','Source pair, external swing and expiry'),
 ('CISD','comparison','fede_cisd_scope424.py','test_fede_october_management_reference_audit495.py','Exact October reference and directional break'),
 ('POI','local_review','fede_m1_selected_poi464.py','test_fede_october_trailing_support493.py','Source POI selection and reaction'),
 ('OB','comparison','fede_historical_ob_roles446.py','test_fede_order_block_primary_review.py','Exact boundary, mitigation, lifecycle'),
 ('VPR','comparison','fede_vpr_scope_audit.py','test_fede_vpr_bpr_caption_inventory.py','Original acronym and geometry; no equivalence inferred'),
 ('Recorrido','comparison','fede_ifvg_path_gate.py','test_fede_ifvg_path_gate.py','Source-defined path and unique gap'),
 ('Objetivo','comparison','fede_2026_m1_objective_ladder.py','test_fede_protected_low_objective_ladder487.py','Intermediate/final selector'),
 ('M1','local_review','fede_m1_original_case_dossier430.py','test_fede_m1_offline_coverage_registry.py','Source adjudication of exposed cases'),
 ('M2','local_review','fede_m2_dossier417.py','test_fede_m2_coverage441.py','Expansion/retracement and prior M1 abstention'),
 ('M3','local_review','fede_m3_dossier420.py','test_fede_2026_m3_subminute_intake.py','Authorized original August 30s data'),
 ('Precedencia','local_review','fede_august_precedence_clocks470.py','test_fede_august_precedence_clocks470.py','Source abstention/precedence'),
 ('SL','local_review','fede_protected_low_risk_geometry488.py','test_fede_protected_low_risk_geometry488.py','Protected reference and offset'),
 ('Sizing','local_review','fede_2026_risk_position_review.py','test_fede_october_management_lot_reconciliation494.py','Authorized actual costs and margin'),
 ('Market','local_review','fede_october_diagnostic_views496.py','smoke_fede_october_flagged_panel497.py','Source order/partial/scale-in policy; guided local entry'),
 ('BE','local_review','fede_october_management_reference_audit495.py','test_fede_october_management_reference_audit495.py','Source trailing and break-even policy'),
 ('Datos','local_review','fede_nt_historical_tick_intake474.py','test_fede_nt_historical_tick_intake474.py','Native contract clock and permission'),
 ('Riesgo','local_review','fede_2026_session_budget_review.py','test_fede_october_management_lot_reconciliation494.py','External execution/capture integration'),
 ('Motor','offline_bridge','fede_ninjatrader_preflight.py','test_fede_ninjatrader_exporter_offline.py','Provider permission and native SDK/feed validation'),
 ('Validaci','metadata_only','fede_validation_intake461.py','test_fede_validation_intake461.py','Frozen protocol and independently admitted unseen data'),
 ('Variantes','comparison','fede_historical_unicorn448.py','test_fede_order_block_primary_review.py','Historical scope and exact exceptions'),
 ('Equilibrium','comparison','fede_historical_quarters442.py','test_fede_historical_quarters442.py','Source presets/phase and range selection'),
 ('Noticias','local_review','fede_integrated_journal_ui.py','smoke_fede_integrated_journal_ui.py','Source news policy and vendor parity; guided fill entry'),
 ('Software','documented','FEDE_TOOL_SOURCE_INVENTORY_2026-12-03.md',None,'Original vendor/preset identity and permissions')
]
def matrix_rows(text):
    rows=[]
    for line in text.splitlines():
        if not line.startswith('| '):continue
        parts=[v.strip() for v in line.strip('|').split('|')]
        if len(parts)==9 and parts[1] in {'PARTIAL','MANUAL_REVIEW_IMPLEMENTED','BLOCKED_INTEGRATION','SOURCE_CLOCK_VERIFIED','BLOCKED_SOURCE','DOCUMENTED_ONLY'}:
            rows.append(parts)
    return rows
def build():
    rows=matrix_rows(MATRIX.read_text(encoding='utf-8'))
    if len(rows)!=len(SPECS):raise ValueError('Matrix component count changed')
    components=[]
    for i,(row,spec) in enumerate(zip(rows,SPECS,strict=True),1):
        prefix,scope,code,test,next_action=spec
        if not row[0].startswith(prefix):raise ValueError('Matrix order changed: '+row[0])
        paths=[code]+([test] if test else [])
        evidence={p:sha(ROOT/p) for p in paths}
        components.append(dict(id=f'F{i:02d}',component=row[0],overall_status=row[1],next_gate=row[7],
            local_scope=scope,representative_artifact_sha256=evidence,remaining=next_action,
            source_certified=False,representative_not_exhaustive=True))
    panel=json.loads((ROOT/'reports/fede_october_flagged_panel_section497_2026-12-13.json').read_text(encoding='utf-8'))
    if len(panel['scenarios'])!=5 or not panel['original_rows_preserved']:raise ValueError('Panel evidence changed')
    journal=(ROOT/'fede_integrated_journal_ui.py').read_text(encoding='utf-8')
    historic=(ROOT/'fede_journal_source_parity_review.py').read_text(encoding='utf-8')
    if 'guided order/fill form; currently technical JSON' not in historic or 'Importar JSON' not in journal:raise ValueError('Guided entry gap requires reassessment')
    return dict(section=498,matrix_sha256=sha(MATRIX),components=components,
        counts=dict(status=dict(Counter(x['overall_status'] for x in components)),next_gate=dict(Counter(x['next_gate'] for x in components)),
                    local_scope=dict(Counter(x['local_scope'] for x in components))),
        latest_local_evidence=dict(october_panel_views=9,native_scenarios=5,expected_flags=sum(len(x['flags']) for x in panel['scenarios']),
            guided_fill_form_status='not_demonstrated_in_current_integrated_partial_fill_panel'),
        next_local_task=dict(id='F19/F27',task='Guided local partial-fill entry editor using existing validated request contract; no broker connection',
            acceptance=['manual fields and explicit parent identity','same validator as JSON import','preview before save','stale revision rejection','no changes to old records','synthetic native UI regression']),
        dependency_order=['G1 source selectors and versioned rule adjudication','G2 native data permission/identity/coverage','G3 integrated rule freeze','G4 independent unseen-data admission','G5 independent performance validation'],
        limitations=['Representative file hashes establish presence, not fresh full-suite tests or complete feature parity.',
            'Local scopes are engineering classifications, not source fidelity or percentage complete.',
            'Existing overall matrix statuses retained. The guided form gap concerns the inspected integrated partial-fill workflow, not every UI.',
            'No original source/audio certification or data acquisition in this section.'],
        source_model_certified=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r['counts']),flush=True)
