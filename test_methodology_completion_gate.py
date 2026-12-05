import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent
REPORT=ROOT/"reports"/"methodology_completion_gate_2026-12-03.json"
DOC=ROOT/"METHODOLOGY_COMPLETION_GATE_2026-12-03.md"


class TestMethodologyCompletionGate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=json.loads(REPORT.read_text(encoding="utf-8"))
        cls.doc=DOC.read_text(encoding="utf-8")

    def test_integration_remains_blocked_until_both_tracks_pass(self):
        self.assertFalse(self.data["integration_gate"]["passed"])
        self.assertTrue(self.data["no_signals"])
        self.assertTrue(self.data["no_backtest_trades"])
        self.assertTrue(self.data["no_live_orders"])

    def test_fede_breaker_is_not_falsely_closed(self):
        topics={x["topic"]:x for x in self.data["fede"]["areas"]}
        breaker=topics["Breaker Blocks"]
        self.assertEqual(breaker["status"],"primary_partial_definition_lifecycle_open")
        self.assertIn("which swing/structure break qualifies",breaker["open"])
        self.assertIn("Days 31/38",breaker["confirmed"])
        self.assertIn("not every FVG-overlapping block is relevant",breaker["confirmed"])
        self.assertIn("24 strict-close-then-later-overlap cases",breaker["open"])
        self.assertIn("remain geometry only, not Breakers",breaker["open"])
        lead=json.loads((ROOT/"reports"/"fede_secondary_breaker_lead_2026-12-03.json").read_text(encoding="utf-8"))
        self.assertEqual(lead["status"],"primary_partial_definition_secondary_lifecycle_details_unverified")
        self.assertEqual(lead["primary_role_status"],"primary_partial_structure_break_rejection_definition_confirmed_lifecycle_unresolved")
        self.assertEqual(lead["primary_source_partial_definition"]["video_id"],"o--7Hb4dloA")
        self.assertEqual(len(lead["primary_source_partial_definition"]["visual_frames_reviewed"]),6)
        self.assertIn("no deterministic candle/zone boundary",lead["primary_source_partial_definition"]["visual_review"])
        self.assertEqual(lead["trade_signals"],0)
        self.assertEqual(lead["source_provenance"]["uploader"],"marcialelian18")
        self.assertEqual(lead["source_provenance"]["internally_stated_plan_date"],"2024-03-01")
        self.assertFalse(lead["source_provenance"]["primary_author_verified"])
        self.assertIn("open of the order-block candle",lead["secondary_version_conflicts"]["cisd_anchor"])
        self.assertIn("close of the last opposite candle",lead["secondary_version_conflicts"]["cisd_anchor"])
        self.assertEqual(self.data["fede"]["source_inventory"]["primary_caption_videos"],50)
        self.assertEqual(self.data["fede"]["source_inventory"]["bootcamp_caption_coverage"],1.0)
        self.assertEqual(self.data["fede"]["source_inventory"]["bootcamp_caption_cues"],65814)
        historical=self.data["fede"]["source_inventory"]["historical_2024_strategy_video"]
        self.assertEqual(historical["video_id"],"rg6Pk9doyAU")
        self.assertEqual(historical["caption_cues"],1287)
        self.assertEqual(historical["caption_track"],"es-orig")
        unicorn=self.data["fede"]["source_inventory"]["historical_2024_unicorn_video"]
        self.assertEqual(unicorn["video_id"],"o--7Hb4dloA")
        self.assertEqual(unicorn["caption_cues"],500)
        self.assertEqual(unicorn["caption_track"],"es-orig")
        playlist=self.data["fede"]["source_inventory"]["bootcamp_official_playlist"]
        self.assertEqual(playlist["entry_count"],57)
        self.assertEqual(playlist["full_lesson_entries"],50)
        self.assertEqual(playlist["short_entries"],7)
        self.assertTrue(playlist["first_50_video_ids_match_caption_archive"])
        smt=self.data["fede"]["source_inventory"]["historical_2024_smt_video"]
        self.assertEqual(smt["video_id"],"4_45yosNbh0")
        ifvg=self.data["fede"]["source_inventory"]["historical_2025_ifvg_videos"]
        self.assertEqual([x["video_id"] for x in ifvg],["VKhWcTvovCc","4pTAGalGa9U"])
        vpr=self.data["fede"]["source_inventory"]["vpr_bpr_terminology_review"]
        self.assertEqual(vpr["vpr_primary_video_count"],5)
        self.assertEqual(vpr["bpr_primary_video_count"],1)
        entry_types=self.data["fede"]["source_inventory"]["historical_2024_ifvg_entry_types_video"]
        self.assertEqual(entry_types["video_id"],"g_2-xiQZVOs")
        self.assertEqual(entry_types["caption_cue_timestamps"],559)
        a_plus=self.data["fede"]["source_inventory"]["historical_2024_a_plus_confirmations_video"]
        self.assertEqual(a_plus["video_id"],"bCt1oslhvY4")
        self.assertEqual(a_plus["caption_cue_timestamps"],391)
        topics={x["topic"]:x for x in self.data["fede"]["areas"]}
        self.assertIn("three descriptive historical patterns",topics["IFVG / POI path"]["confirmed"])
        self.assertIn("either order",topics["BOS / CHoCH / MSS"]["confirmed"])
        self.assertEqual(self.data["fede"]["tool_inventory_count"],14)
        self.assertEqual(self.data["fede"]["source_inventory"]["bootcamp_official_lessons"],50)

    def test_fede_event_selection_and_daily_history_are_open(self):
        topics={x["topic"]:x for x in self.data["fede"]["areas"]}
        self.assertEqual(topics["Six historical event adjudications"]["status"],"not_closed")
        external=topics["Daily external/internal liquidity"]
        self.assertIn("151 confirmed-pivot candidate observations",external["confirmed"])
        self.assertIn("zero source-adjudicated causal-swing selections",external["open"])
        bos=topics["BOS / CHoCH / MSS"]
        self.assertIn("wick-only, same-bar wick+close",bos["confirmed"])
        self.assertIn("Definitive-2026 BOS/CHoCH wick-vs-close qualification",bos["open"])
        self.assertIn("2026-05-26",topics["Six historical event adjudications"]["open"])
        self.assertIn("News Data High / Data Low",topics)
        self.assertIn("Quarter Theory",topics)
        self.assertIn("Trend recognition / HH-HL / LL-LH (Day 8)",topics)
        self.assertIn("Simplified Daily Bias process (Day 35)",topics)
        self.assertIn("Definitive 2026 video visual review",topics)
        self.assertEqual(self.data["fede"]["definitive_2026_visual_review_status"],"partial_primary_video_frame_review_six_event_gallery_still_pending")
        self.assertIn("BOS / CHoCH / MSS",topics)
        breaker=topics["Breaker Blocks"]
        self.assertEqual(breaker["status"],"primary_partial_definition_lifecycle_open")
        self.assertIn("exact block/area where price previously broke structure",breaker["confirmed"])
        self.assertIn("invalidation, mitigation or expiry",breaker["open"])

    def test_cisd_primary_source_rule_is_partial_and_anchor_open(self):
        sources=self.data["fede"]["source_inventory"]
        day34=sources["historical_2025_cisd_day34_video"]
        self.assertEqual(day34["video_id"],"9p50OI_ZkOQ")
        backtest=sources["historical_2025_cisd_backtesting_video"]
        self.assertEqual(backtest["video_id"],"QurhLU2tpns")
        self.assertEqual(backtest["caption_cue_timestamps"],2956)
        cisd={x["topic"]:x for x in self.data["fede"]["areas"]}["CISD"]
        self.assertEqual(cisd["status"],"partial_anchor_unresolved")
        self.assertIn("Order Block",cisd["confirmed"])
        self.assertIn("body close",cisd["confirmed"])
        self.assertIn("multi-candle opposing series",cisd["open"])
        ob=sources["historical_2025_order_block_day18"]
        self.assertEqual(ob["video_id"],"cxOu2bcgDjo")
        self.assertEqual(ob["caption_cues"],2100)
        ob_area={x["topic"]:x for x in self.data["fede"]["areas"]}["Order Blocks"]
        self.assertIn("decisional OB",ob_area["confirmed"])
        self.assertIn("refinement changes mitigation",ob_area["open"])
        self.assertIn("Day18 OB zone geometry and Day34 CISD reference anchor are separate",ob_area["confirmed"])
        self.assertIn("CISD anchor evidence does not settle the OB zone boundary",ob_area["open"])
        self.assertIn("body close beyond the CISD reference is not an OB mitigation/invalidation rule",cisd["confirmed"])
        self.assertIn("do not use either to set OB zone geometry or mitigation",cisd["open"])
        breaker_source=sources["historical_2025_breaker_poi_crosscheck"]
        self.assertEqual(breaker_source["video_id"],"2AX0Qx054CQ")
        breaker_area={x["topic"]:x for x in self.data["fede"]["areas"]}["Breaker Blocks"]
        self.assertIn("Day44",breaker_area["confirmed"])
        self.assertIn("retest depth",breaker_area["open"].lower())
        topdown=sources["historical_2025_top_down_day47"]
        self.assertEqual(topdown["video_id"],"IBQs-wdBQ6g")
        liquidity={x["topic"]:x for x in self.data["fede"]["areas"]}["Daily external/internal liquidity"]
        self.assertIn("internal low",liquidity["confirmed"])
        structure={x["topic"]:x for x in self.data["fede"]["areas"]}["BOS / CHoCH / MSS"]
        self.assertIn("causal swing",structure["confirmed"])
        ph=sources["historical_2025_protected_high_day26"]
        self.assertEqual(ph["video_id"],"l568b_-taTY")
        pl=sources["historical_2025_protected_low_checklist"]
        self.assertEqual(pl["video_id"],"1lyqcNHUeo8")
        protected={x["topic"]:x for x in self.data["fede"]["areas"]}["SMT / protected swings"]
        self.assertIn("Protected High example",protected["confirmed"])
        self.assertIn("Protected Low example",protected["confirmed"])
        self.assertIn("not proven symmetric",protected["open"])
        self.assertIn("Day26 explicitly defines SMT-confluence expiry at the intended movement/objective",protected["confirmed"])
        self.assertIn("Protected-swing selector",protected["open"])
        day35=sources["historical_2025_day35_daily_bias_workflow"]
        self.assertEqual(day35["video_id"],"RkV4Op4S3CA")
        current_bias=sources["definitive_2026_daily_bias_context"]
        self.assertEqual(current_bias["video_id"],"IzV6U0RjU7k")
        daily={x["topic"]:x for x in self.data["fede"]["areas"]}["Daily Bias"]
        self.assertIn("1H/4H/15m trend alignment",daily["confirmed"])
        self.assertIn("historical 2025 four-step checklist PDH/PDL close rule",daily["confirmed"])
        self.assertIn("not applicable to definitive 2026",daily["confirmed"])
        self.assertIn("2025 PDCC/PDH/PDL approach remains current",daily["open"])
        framework=sources["definitive_2026_model_framework_poi_review"]
        self.assertEqual(framework["video_id"],"IzV6U0RjU7k")
        poi={x["topic"]:x for x in self.data["fede"]["areas"]}["IFVG / POI path"]
        self.assertIn("FVG as the POI example",poi["confirmed"])
        self.assertIn("No ranked hierarchy",poi["open"])
        models={x["topic"]:x for x in self.data["fede"]["areas"]}["Definitive 2026 models and risk"]
        self.assertIn("M1 opening manipulation",models["confirmed"])
        self.assertIn("Six independent events",models["open"])
        self.assertIn("M1 first, M2 only if M1 has no valid entry",models["confirmed"])
        self.assertIn("manual tri-state adjudications only",models["open"])
        event197=sources["historical_2026_event_197_chronology_review"]
        self.assertEqual(event197["event_id"],"2026-07-31|ny_am_0930_1100|prev_week_low|5m|197")
        self.assertEqual(event197["manual_adjudication_increment"],0)
        events={x["topic"]:x for x in self.data["fede"]["areas"]}["Six historical event adjudications"]
        self.assertIn("10:07 penetration",events["confirmed"])
        self.assertIn("M1-vs-M3",events["open"])
        subminute=sources["historical_2026_subminute_data_availability_audit"]
        self.assertEqual(subminute["status"],"no_relevant_subminute_data_for_six_events")
        self.assertEqual(subminute["relevant_subminute_files_for_six_dates"],[])
        self.assertIn("2026-11-09",subminute["unrelated_tick_sample"])
        self.assertIn("no correctly dated tick/seconds/15s/30s files",events["open"])

    def test_fabio_methods_are_separated_and_mbo_gap_is_explicit(self):
        topics={x["topic"]:x for x in self.data["fabio"]["areas"]}
        self.assertEqual(topics["Deep Trades / MBO"]["status"],"vendor_spec_confirmed_nq_sample_and_parser_blocked")
        self.assertIn("No NQ/MNQ MBO sample",topics["Deep Trades / MBO"]["open"])
        self.assertEqual(topics["Deep Frame Engine"]["status"],"primary_presentation_caption_reviewed_formula_and_visual_review_open")
        reviewed=self.data["fabio"]["source_inventory"]["full_transcript_sources_reviewed"]
        self.assertIn("Deep Frame Engine Nov 13 presentation (full 59:18 English en-orig auto-caption track)",reviewed)
        self.assertIn("Deep Trades Reversal Nov 25 live (full 41:06 English en-orig auto-caption track; supersedes Spanish translation)",reviewed)
        self.assertIn("My Signature Orderflow Model (Fabervaale ENG, 11:32 English auto-caption transcript; 2026-02-21; original audio/chart not manually verified)",reviewed)
        self.assertIn("official calculation manual",self.data["fabio"]["source_inventory"]["full_transcript_or_official_manual_missing"][0])
        self.assertEqual(topics["Five structural edges"]["status"],"high_level_primary_overview")
        self.assertIn("source-bounded VSA feature module",topics["Deep Effort"]["confirmed"])
        self.assertIn("caller-thresholded executed bid/ask reward asymmetry",topics["Deep Effort"]["confirmed"])
        self.assertIn("not the proprietary Deep-M Effort",topics["Deep Effort"]["open"])
        self.assertIn("does not prove passive absorption or exhaustion",topics["Deep Effort"]["open"])
        self.assertIn("not confirmed to be the same study",topics["Deep Effort"]["open"])
        drift=topics["Intraday drift / trend following"]
        self.assertIn("second-box stop-to-entry",drift["confirmed"])
        self.assertIn("official Deep-M Effort (NQ) Help Center updated 2026-11-19",drift["confirmed"])
        self.assertIn("not proven to map to the official vendor product Deep-M Effort (NQ)",drift["open"])
        self.assertIn("short-side symmetry remain unresolved",drift["open"])
        ivb=topics["IVB Model 1 and 2"]
        self.assertIn("all first boundary returns are in the breakout minute",ivb["confirmed"])
        self.assertIn("VAL-to-POC reload region",ivb["confirmed"])
        self.assertIn("VAL-to-POC interval is now explicitly measured",ivb["confirmed"])
        self.assertIn("No source-qualified retest/acceptance rule",ivb["open"])
        self.assertIn("auto-caption mirror",ivb["open"])
        self.assertIn("68% value-area fraction is not Fabio-confirmed",ivb["open"])
        auction=topics["Auction Market Theory / value acceptance"]
        self.assertIn("both price and volume",auction["confirmed"])
        self.assertIn("not acceptance labels",auction["open"])
        es_profile=topics["Profile framing / developing cash profile"]
        self.assertIn("78 five-minute rows",es_profile["confirmed"])
        self.assertIn("multi-day overlap/merge",es_profile["open"])
        candle=topics["Candle-profile scalping"]
        self.assertIn("three-way value-area/candle/delta alignment",candle["confirmed"])
        self.assertIn("Only one NQ session",candle["open"])

    def test_completion_document_states_exact_gate(self):
        self.assertIn("Integration gate has not passed",self.doc)
        self.assertIn("Complete the primary-source Breaker lifecycle",self.doc)
        self.assertIn("Confirm the definitive 2026 Daily Bias calculation",self.doc)
        self.assertIn("2025 continuation/rebalance IFVG models",self.doc)
        self.assertIn("Compare the 2024 three IFVG entry patterns",self.doc)
        self.assertIn("exact CISD candle/anchor",self.doc)
        self.assertIn("FEDE_CISD_PRIMARY_SOURCE_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("FEDE_ORDER_BLOCK_PRIMARY_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("Day18's historical OB criteria",self.doc)
        self.assertIn("Fede Order Block zone vs CISD reference - 2026-12-04",self.doc)
        self.assertIn("Fede Breaker partial primary definition - 2026-12-04",self.doc)
        self.assertIn("FEDE_BREAKER_SOURCE_GATE_2026-12-04.md",self.doc)
        self.assertIn("42 zone geometries and 56 anchor variants",self.doc)
        self.assertIn("FEDE_OB_CISD_ANCHOR_SEPARATION_2026-12-04.md",self.doc)
        self.assertIn("Confirm definitive 2026 external/internal swing selection",self.doc)
        self.assertIn("FEDE_STRUCTURE_EXTERNAL_INTERNAL_PRIMARY_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("Resolve whether Day26's SMT-based Protected High",self.doc)
        self.assertIn("FEDE_PROTECTED_HIGH_LOW_PRIMARY_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("Confirm whether definitive 2026 uses a separate Daily Bias",self.doc)
        self.assertIn("FEDE_DAILY_BIAS_HTF_CONTEXT_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("Fabio ORB/IVB causal path audit - 2026-12-04",self.doc)
        self.assertIn("Fabio IVB primary-video source separation - 2026-12-04",self.doc)
        self.assertIn("Fabio Deep Effort bid/ask reward diagnostic - 2026-12-04",self.doc)
        self.assertIn("Fabio NASDAQ Effort / Deep-M Effort alias boundary - 2026-12-04",self.doc)
        self.assertIn("FABIO_NASDAQ_EFFORT_NAME_RECONCILIATION_2026-12-04.md",self.doc)
        self.assertIn("FABIO_DEEP_EFFORT_SIDE_EFFORT_STUDY_2026-12-04.md",self.doc)
        self.assertIn("The Model 1 bullish VAL-to-POC interval was also audited",self.doc)
        self.assertIn("reports/fabio_orb_ivb_source_reconciliation_2026-12-04.json",self.doc)
        self.assertIn("not source-qualified retests",self.doc)
        self.assertIn("FEDE_DEFINITIVE_2026_MODEL_FRAMEWORK_POI_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("Adjudicate all six historical events against the definitive 2026 M1/M2/M3 framework",self.doc)
        self.assertIn("FEDE_B2026_EVENT_197_CHRONOLOGY_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("FEDE_B2026_SUBMINUTE_DATA_AVAILABILITY_AUDIT_2026-12-04.md",self.doc)
        self.assertIn("do not infer intrabar order",self.doc.lower())
        self.assertIn("Fede causal swing break audit - 2026-12-04",self.doc)
        self.assertIn("Zero manual causal-swing selections",self.doc)
        self.assertIn("FEDE_CAUSAL_SWING_BREAK_AUDIT_2026-12-04.md",self.doc)
        self.assertIn("Fede Protected High/Low and SMT lifecycle separation - 2026-12-04",self.doc)
        self.assertIn("former SMT level becomes liquidity",self.doc)
        self.assertIn("Fabio ES cash-session profile extension - 2026-12-04",self.doc)
        self.assertIn("Fabio aggressive Candle Profile source-bounded gate - 2026-12-04",self.doc)
        self.assertIn("FABIO_CANDLE_PROFILE_SCALP_REVIEW_2026-12-04.md",self.doc)
        self.assertIn("same-sign VAL/VAH movement definition",self.doc)
        self.assertIn("A08 - Candle Profile source-bounded gate update - 2026-12-04",self.doc)
        self.assertIn("Fede definitive 2026 M1/M2/M3 precedence - 2026-12-04",self.doc)
        self.assertIn("FEDE_2026_SCENARIO_PRECEDENCE_GATE_2026-12-04.md",self.doc)
        self.assertIn("FABIO_ES_AUCTION_PROFILE_OBSERVATION_2026-12-04.md",self.doc)
        self.assertIn("manual adjudications remain zero",self.doc)
        self.assertIn("MBO-capable historical sample",self.doc)


if __name__=="__main__":
    unittest.main()
