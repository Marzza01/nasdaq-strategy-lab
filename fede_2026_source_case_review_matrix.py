"""Map retrospective source examples to manual review fields without backdating."""
from collections import Counter
from datetime import datetime
from hashlib import sha256
import json
from fede_2026_model_review_contract import MODELS,SHARED,SPECIFIC,review
from fede_2026_source_schedule import NY
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_2026_source_case_review_matrix_2026-12-08.json"
DOCS=ROOT/"Fede/Research_Package_v14/Docs Modelo de Fede"
STATUSES=("source_example_supported","approximate_local_match","unresolved")
CASES={
 "M1":{"date":"2026-08-17","cut":"09:33","seconds":60,"cut_kind":"historical_strict_close_comparator"},
 "M2":{"date":"2026-08-19","cut":"09:47","seconds":60,"cut_kind":"historical_strict_close_comparator"},
 "M3":{"date":"2026-08-20","cut":"09:55","seconds":30,"cut_kind":"context_cut_not_trigger"},
}

def item(status,source,observation,blocker,market_clock=None):
    if status not in STATUSES or not source or not observation or not blocker:
        raise ValueError("Incomplete evidence record")
    return {"status":status,"video_offsets":source,"observation":observation,
            "remaining_blocker":blocker,"local_market_observation_available_by":market_clock,
            "decision_time_assertion":None}

def fields(model,r):
    a=r["symbols"]["MNQ"]; b=r["symbols"]["NQ"]
    if model=="M1":
        for x in (a,b):
            assert x["same_close_inversion_creation_bars"]==["09:26","09:31"]
            assert x["poi"]["available"]=="09:00"
            assert x["target"]["first_touch_by_decision"] is None
        return {
          "liquidity_selection":item("approximate_local_match","19:30-19:46","Two illustrative highs 09:10/09:27; first breaches 09:25/09:30.","Neither high uniquely identified by source.","09:33"),
          "poi_reaction":item("approximate_local_match","19:21-19:39","30m bearish gap known 09:00, contact by 09:31, close below by 09:32.","Exact source lower edge and qualifying reaction not certified.","09:32"),
          "ifvg_invalidation":item("unresolved","19:30-19:46","Two historical 1m inversions at the same completed close.","Selected gap and first accepted wick/body trigger unresolved.","09:33"),
          "target_selection":item("approximate_local_match","18:57-19:15;19:42","08:49 low known 08:51/08:52; observed unreached through comparator.","Exact reference price and rule for ranking targets unresolved.","09:33"),
          "path_clarity":item("unresolved","19:30-19:46","Narration describes one invalidated FVG; local full-prefix count is two.","Source leg origin and zone eligibility unresolved.","09:33"),
          "htf_context_reviewed":item("source_example_supported","19:11-19:36","Bearish context and higher timeframe views described.","No independently reconstructed source-selected swings or causal bias."),
          "opening_manipulation":item("source_example_supported","19:30-19:46","Opening spike into upper POI and bearish displacement illustrated.","Exact selected highs and manipulation definition not fixed.","09:33")}
    if model=="M2":
        for x in (a,b):
            assert x["one_minute_inversion_identity"]
            assert x["five_minute_poi"]["available"]=="09:45"
            assert x["target"]["first_hit_after_bar_before_decision"] is None
        return {
          "liquidity_selection":item("unresolved","17:18-17:45","Continuation narrative does not require an identical M1 sweep.","No selected prior sweep reference or adjudicated absence."),
          "poi_reaction":item("approximate_local_match","17:18-17:45","5m bearish POI and 1m gap both available 09:45; contact by 09:46.","Drawn POI lower boundary differs; reaction rule unresolved.","09:47"),
          "ifvg_invalidation":item("approximate_local_match","17:38-17:54","Marked 1m zone compatible with prior wick and later strict close.","No explicit rejection of wick-only or verified first accepted trigger.","09:47"),
          "target_selection":item("approximate_local_match","17:24-17:45;18:01","07:45 5m low known 07:55/08:00; separate 09:42 1m intermediate level.","Exact target rank and drawing offset unresolved.","09:47"),
          "path_clarity":item("unresolved","17:35","Single FVG narrated; one same-close local inversion.","Same-close count does not establish full selected path."),
          "htf_context_reviewed":item("source_example_supported","17:18-17:38","Higher context and 5m POI reviewed in teaching example.","No causal source-selected HTF direction reconstruction."),
          "expansion":item("source_example_supported","17:18-17:38","Source identifies directional expansion before pullback.","Quantitative start/end and structure selection unresolved."),
          "pullback":item("source_example_supported","17:38-17:45","Source identifies retracement into marked area.","No exact source-eligible pullback definition."),
          "continuation":item("source_example_supported","17:35-17:54","Source labels illustrative bearish continuation.","Future continuation outcome cannot certify a decision-time assertion.")}
    if model=="M3":
        for x in (a,b):
            assert x["swept_low"]["1m_close_below_observed"]
            assert not x["swept_low"]["5m_close_below_observed"]
            assert x["upper_reference"]["first_touch_after_origin_by_cut"] is None
        assert not r["subminute_ohlc_verified"]
        return {
          "liquidity_selection":item("approximate_local_match","13:53-14:48","09:20 low; breach 09:52, recovery 09:53; 1m and 5m close differ.","Exact source sweep/reclaim timeframe rule unresolved.","09:55"),
          "poi_reaction":item("approximate_local_match","14:40-14:55","5m bullish FVG known 08:55, contact by 09:54.","Exact upper edge and qualifying reaction unresolved.","09:54"),
          "ifvg_invalidation":item("unresolved","14:48-15:28","Retrospective 30s zone, wick/body geometry; only minute comparator.","Missing original subminute OHLC and first accepted trigger."),
          "target_selection":item("approximate_local_match","15:15-15:28","09:48 high known 09:50 in width 1; unreached through context cut.","Tool endpoint changes and exact selected objective unresolved.","09:55"),
          "path_clarity":item("unresolved","14:55-15:28","30s marked zone; no independent path reconstruction.","Need verified 30s bars and source path definition."),
          "htf_context_reviewed":item("source_example_supported","13:28-14:48","Source describes bearish overall context with bullish retracement.","No universal countertrend rule or causal swing selection."),
          "retracement":item("source_example_supported","11:51-12:39;13:53-15:28","Source labels example as retracement.","Earlier opportunities and precise fallback eligibility not adjudicated.")}
    raise ValueError("Unknown model")

def build():
    cases={}; counts=Counter(); inputs={}
    coverage=ROOT/"reports/fede_2026_subminute_coverage_2026-12-08.json"
    cov=json.loads(coverage.read_text(encoding="utf-8"))
    inputs[coverage.name]=sha256(coverage.read_bytes()).hexdigest()
    for model,c in CASES.items():
        p=ROOT/f"reports/fede_2026_{model.lower()}_poi_target_crosscheck_2026-12-08.json"
        r=json.loads(p.read_text(encoding="utf-8"))
        if r["case_date"]!=c["date"] or r["source_id"]!="IzV6U0RjU7k" or r["source_execution_verified"]:
            raise ValueError("Source report mismatch")
        seq=DOCS/f"Fede_IFVG_2026_{model}_Sequence_Review_v1_2026-12-08.md"
        for path in (p,seq): inputs[path.name]=sha256(path.read_bytes()).hexdigest()
        f=fields(model,r)
        if set(f)!=set(SHARED+SPECIFIC[model]): raise ValueError("Field mismatch")
        cutoff=datetime.fromisoformat(c["date"]+"T"+c["cut"]).replace(tzinfo=NY)
        for x in f.values():
            clock=x["local_market_observation_available_by"]
            if clock and datetime.fromisoformat(c["date"]+"T"+clock).replace(tzinfo=NY)>cutoff:
                raise ValueError("Future local observation")
            counts[x["status"]]+=1
        # Retrospective source descriptions are not evidence known at historical decision.
        result=review(decision=cutoff,opportunities=dict.fromkeys(MODELS),trade_taken=None,day_suitable=None,
          conditions={},trigger_seconds=c["seconds"],coverage=None)
        if result["status"]!="abstain_or_review" or result["execution_authorized"]:
            raise ValueError("Retrospective promotion")
        sub=cov["source_examples"][c["date"]]
        if sub["30s_bars_0915_1100"] or sub["tick_file_range_overlaps_window"]:
            raise ValueError("Source coverage changed; re-review required")
        session={"day_suitable":"unresolved","trade_taken":"unresolved","earlier_opportunities":"unresolved",
          "note":"At 17:00 the source mentions a poor M1 trade on the M2 example date. This raises a budget conflict if executed; exact prior execution and timing not independently verified. Do not infer M1 no_entry or missed." if model=="M2" else "Source labels the teaching example; no complete decision-time session ledger."}
        cases[model]={**c,"fields":f,"session_review":session,
          "data_review":"original_30s_unavailable" if model=="M3" else "local_1m_geometry_compatible_exact_feed_unverified",
          "contract_result":result,"source_label_is_not_live_adjudication":True}
    counts["fields"]=sum(counts.values())
    return {"source_id":"IzV6U0RjU7k","input_hashes":inputs,"cases":cases,"field_counts":dict(counts),
      "source_examples":3,"decision_time_assertions":0,"ready_cases":0,
      "retrospective_only":True,"signals":0,"backtest_trades":0,"execution_authorized":False}

if __name__=="__main__":
    r=build()
    PUBLIC.write_text(json.dumps(r,indent=2)+chr(10),encoding="utf-8")
    print(json.dumps({"field_counts":r["field_counts"],"cases":{m:{k:v["status"] for k,v in x["fields"].items()} for m,x in r["cases"].items()}},indent=2))
