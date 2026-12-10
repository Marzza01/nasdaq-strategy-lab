"""Bounded historical journal source reconciliation, not vendor parity or execution."""
import json
from hashlib import sha256
from fede_2026_asia_pm_candidates import ROOT
from fede_day33_opportunity_review import FIELDS,GROUPS,ORIGINS
from fede_local_opportunity_ui import LABELS
from fede_historical_journal_review import DAY_FIELDS

PUBLIC=ROOT/"reports/fede_journal_source_parity_review_2026-12-09.json"
SOURCES={
 "visual":"fede_day33_primary_journal_visual_reconciliation_2026-12-09.json",
 "historical":"fede_historical_journal_and_checklist_review_2026-12-09.json",
 "opportunity":"fede_day33_opportunity_review_2026-12-09.json",
 "store":"fede_local_opportunity_store_2026-12-09.json",
 "ui":"fede_local_opportunity_ui_2026-12-09.json",
 "charts":"fede_local_chart_journal_ui_2026-12-09.json",
 "bundle":"fede_local_journal_bundle_2026-12-09.json",
 "backup":"fede_local_journal_backup_2026-12-09.json",
 "daily_store":"fede_local_journal_store_2026-12-09.json",
 "daily_ui":"fede_local_journal_ui_2026-12-09.json"}
DOCS=("Fede_Day33_Journal_Source_Review_v1_2026-12-07.md",
      "Fede_Day33_Journal_Primary_Visual_Reconciliation_v1_2026-12-09.md",
      "Fede_Historical_Journal_and_Checklist_Review_v1_2026-12-09.md")
# "represented" means a manual local counterpart, not verified source semantics.
MAPPING={
 "date":("source_date","represented","Civil source date; source timezone not established."),
 "bias":("bias","represented","Manual label, no automatic bias adjudication."),
 "confluences":("confluences","represented","Manual supplied list; tags not proof of triggers."),
 "risk_percent":("reported_risk_percent","represented","Exact nonnegative reported percentage; no sizing or mandatory historical risk."),
 "trade_type_grade":("grade","represented","Manual grade even on unexecuted setups; no A/A+ classifier."),
 "trade_reason":("analysis_notes / abstention_reason","represented","Manual reason; may remain unknown in retrospective opportunities."),
 "corrections":("correction_notes","represented","Revisions separate from initial assertions."),
 "emotions":("emotional_state","represented","Manual free text."),
 "RRR":("reported_rrr / rrr_interpretation / planned_rrr","partial","Original RRR meaning unresolved; computed net R is separate."),
 "schedule_time":("reported_clock / event_at","partial","HH:MM label stored; actual aware event clock unknown in source cases."),
 "result":("reported_outcome","represented","Reported win/loss/none is not authenticated P&L."),
 "ideal_trade":("ideal_trade_notes / ideal_chart_refs","represented","Separate counterfactual, never promoted to execution.")}
for group in GROUPS:
 MAPPING["after_picture_"+group]=("after_chart_refs."+group,"represented","Multiple manual refs; PNG local preview, external links retained as text only.")
TRADEPATH={
 "analysis notes":("manual day/trade notes","represented"),
 "realized RR":("closed MNQ net over supplied initial risk","partial"),
 "entry and exit times":("aware supplied entry and distinct exits","partial"),
 "points and costs":("contract-weighted MNQ points, supplied commission","partial"),
 "mistake tags":("manual daily list","represented"),
 "emotional state":("manual text","represented"),
 "setup rating":("manual supplied trade rating","represented"),
 "submit":("local confirmed SQLite save","partial")}
WORKFLOWS=[
 ("daily_journaling","represented","Day33 13:54-14:17","Explicit no-trade status and reason; absent day distinct from reported no trade."),
 ("multiple_entries_per_date","represented","Day33 frame 780","Opportunity IDs separate per origin; not a 2026 trade-count rule."),
 ("calendar_view","missing","Day33 frame 780","Current list by origin, no calendar view."),
 ("no_trade_review","represented","Day33 frame 70","No-trade may have grade/risk/RRR; no execution inferred."),
 ("actual_vs_ideal","partial","Day33 09:03-09:22 / frames 90,400","Separate notes and chart references; no explicit identity link between supplied fill and opportunity."),
 ("recurring_error_review","partial","Day33 09:28-10:13","Daily mistake tags and correction notes stored, no scoped recurring-error counts."),
 ("result_consistency_review","partial","Day33 12:57-13:45","Individual supplied MNQ metrics only; no verified complete-day or period result distribution."),
 ("multi_timeframe_chart_review","represented","Day33 frames 90,151,185,650","Five groups plus ideal refs; local PNG, no synchronized chart series or external access."),
 ("external_notion_tradepath_integration","missing","Day33 / July historical report","No original workspace, vendor submission, API or full schema access.")]
ENGINEERING_GAPS=[
 "guided order/fill form; currently technical JSON",
 "daily supplied-fill store lacks explicit origin namespace",
 "no authenticated account or fill data; MNQ only, one full entry and distinct exit clocks",
 "no automatic backup, encryption, off-device backup, asset cleanup or human layout certification",
 "no automatic source import; external references are text only",
 "no quantitative grading, probability, mandatory universal risk or 2026 ledger bridge"]
def build():
    paths={k:ROOT/"reports"/n for k,n in SOURCES.items()}
    r={k:json.loads(p.read_text(encoding="utf-8")) for k,p in paths.items()}
    assert r["visual"]["source_id"]=="4lS0aS8TIG0" and r["visual"]["sample_count"]==12
    assert r["visual"]["visible_page_properties"]==17
    props=r["visual"]["property_coverage"]
    assert set(MAPPING)=={x["property"] for x in props}
    assert set(FIELDS)==set(LABELS)==set(r["ui"]["fields"])==set(r["opportunity"]["fields"])
    assert tuple(r["charts"]["opportunity_groups"])==GROUPS
    assert tuple(r["store"]["origins"])==ORIGINS and r["store"]["explicit_origin_queries"]
    assert r["ui"]["field_evidence_editor"] and r["charts"]["native_preview"]
    assert r["bundle"]["all_revision_references"] and r["backup"]["opportunity_export_origin_required"]
    assert {"mistake_tags","emotional_state","correction_notes","ideal_trade_review"}<=set(DAY_FIELDS)
    assert set(TRADEPATH)=={x["field"] for x in r["historical"]["coverage"]}
    assert not r["historical"]["external_integration"] and not r["visual"]["findings"]["full_notion_schema_verified"]
    assert not r["opportunity"]["source_case_adjudicated"]
    assert all(x["actual_fill"] is None and x["decision_time_fields"] is None for x in r["opportunity"]["source_case_documentary_summaries"])
    rows=[{"property":x["property"],"at_section_152":x["status"],"local_counterpart":MAPPING[x["property"]][0],
           "status":MAPPING[x["property"]][1],"limit":MAPPING[x["property"]][2]} for x in props]
    workflows=[{"workflow":name,"status":status,"evidence":ref,"limit":limit} for name,status,ref,limit in WORKFLOWS]
    tradepath=[{"function":x["field"],"local_counterpart":TRADEPATH[x["field"]][0],"status":TRADEPATH[x["field"]][1]} for x in r["historical"]["coverage"]]
    docpaths=[ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"/n for n in DOCS]
    def counts(rows):return {k:sum(x["status"]==k for x in rows) for k in ("represented","partial","missing")}
    return {"source_id":"4lS0aS8TIG0","source_version":"historical_2025_only",
        "input_hashes":{p.relative_to(ROOT).as_posix():sha256(p.read_bytes()).hexdigest() for p in [*paths.values(),*docpaths]},
        "property_rows":rows,"property_counts":counts(rows),"workflow_rows":workflows,"workflow_counts":counts(workflows),
        "tradepath_rows":tradepath,"tradepath_counts":counts(tradepath),"engineering_gaps":ENGINEERING_GAPS,
        "source_examples":4,"causal_assertions_added":0,"actual_trades_inferred":0,
        "source_template_exact_parity":False,"vendor_integration":False,"new_media_reviewed":False,
        "actual_user_data_accessed":False,"source_2026_rule_confirmed":False,
        "execution_authorized":False,"signals":0,"backtest_trades":0}

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
