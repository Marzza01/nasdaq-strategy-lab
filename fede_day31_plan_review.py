"""Historical Day31 plan audit over supplied journal records, not a trading gate."""
from datetime import date,time
from fractions import Fraction
from fede_2026_source_schedule import NY
from fede_2026_opportunity_ledger_review import ident
from fede_august_session_market_consistency import stamp
from fede_b2026_execution_spec import exact_number
from fede_local_journal_store import verified_payload,decode,digest,canonical

SCOPE="HISTORICAL_2025_ONLY"
SOURCE_IDS=("8-gG13AyuSA","WYHsyIX40XU")
CONTEXT_KEYS={"known_at","evidence_ref","news_exception","perfect_setup","am_accumulated","lunch_distribution","aligned_bias","ifvg","cisd","news_coverage","news_events"}
NEWS_KEYS={"event_id","impact","currency","scheduled_at","schedule_known_at","release_at","release_known_at","evidence_ref","relevant_to_entry"}

def shape(x,keys,label):
    if not isinstance(x,dict) or set(x)!=keys:raise ValueError("Exact "+label+" required")

def tri(x):
    if x is not None and type(x) is not bool:raise ValueError("Explicit tri-state required")
    return x

def audit_context(entry,ctx):
    """All checks are retrospective on supplied entry-time evidence."""
    t=entry.astimezone(NY).time()
    window="regular_am" if time(9,30)<=t<time(11) else "premarket" if t<time(9,30) else "lunch" if t<time(12) else "outside_described_window"
    if ctx is None:
        return dict(window=window,window_status="matches_regular_window" if window=="regular_am" else "unresolved",
            news_status="unresolved",bias_status="unresolved",trigger_status="unresolved",context_sha256=None,
            violations=[],unresolved=["entry_context_missing"])
    shape(ctx,CONTEXT_KEYS,"historical entry context")
    known=stamp(ctx["known_at"])
    if known>entry:raise ValueError("Historical entry context known after entry")
    ident(ctx["evidence_ref"])
    for k in ("news_exception","perfect_setup","am_accumulated","lunch_distribution","aligned_bias","ifvg","cisd","news_coverage"):tri(ctx[k])
    violations=[];unresolved=[];news=[]
    if not isinstance(ctx["news_events"],list):raise ValueError("News list required")
    seen=set()
    for e in ctx["news_events"]:
        shape(e,NEWS_KEYS,"news event")
        event_id=ident(e["event_id"]);ident(e["evidence_ref"])
        if event_id in seen:raise ValueError("Duplicate news event")
        seen.add(event_id)
        sched=stamp(e["scheduled_at"]);sk=stamp(e["schedule_known_at"])
        if sk>known:raise ValueError("News schedule known after declared context")
        if e["impact"] not in ("red","orange","yellow","gray","unknown"):raise ValueError("Declared impact required")
        ident(e["currency"]);relevant=tri(e["relevant_to_entry"])
        if (e["release_at"] is None)!=(e["release_known_at"] is None):raise ValueError("Incomplete release evidence")
        released=False
        if e["release_at"] is not None:
            a,k=stamp(e["release_at"]),stamp(e["release_known_at"])
            if not a<=k<=known:raise ValueError("Release not known at declared context")
            released=True
        # An afternoon scheduled event does not itself establish a morning
        # prohibition. Relevance is explicit and never inferred from event name.
        if e["currency"]!="USD" or e["impact"] not in ("red","unknown"):state="outside_red_usd_review"
        elif relevant is False:state="declared_not_relevant_to_entry"
        elif relevant is None or e["impact"]=="unknown":state="relevance_or_impact_unresolved";unresolved.append("news_scope:"+event_id)
        elif not released:state="release_not_known";violations.append("relevant_red_usd_release_not_known:"+event_id)
        else:state="release_declared_known"
        news.append(dict(event_id=event_id,scheduled_at=sched.isoformat(),state=state))
    if ctx["news_coverage"] is not True:unresolved.append("news_coverage_unconfirmed")
    news_status="reported_violation" if any(v.startswith("relevant_red") for v in violations) else "unresolved" if any(v.startswith("news_") for v in unresolved) else "no_conflict_in_declared_news"
    if window=="regular_am":ws="matches_regular_window"
    elif window=="premarket":
        ws="exception_declared_not_certified" if ctx["news_exception"] is True and ctx["perfect_setup"] is True and news_status=="no_conflict_in_declared_news" and any(e["state"]=="release_declared_known" for e in news) else "exception_unresolved"
    elif window=="lunch":ws="exception_declared_not_certified" if ctx["am_accumulated"] is True and ctx["lunch_distribution"] is True else "exception_unresolved"
    else:ws="outside_described_window";violations.append("outside_described_window")
    if ws=="exception_unresolved":unresolved.append("window_exception_unresolved")
    bias="aligned_declared" if ctx["aligned_bias"] is True else "counter_bias_declared" if ctx["aligned_bias"] is False else "unresolved"
    if bias=="counter_bias_declared":violations.append("counter_bias_declared")
    elif bias=="unresolved":unresolved.append("bias_unresolved")
    # Do not disambiguate IFVG OR CISD from noisy captions. A clear absence
    # of both can be flagged; one present never certifies a source trigger.
    trigger="both_absent_declared" if ctx["ifvg"] is False and ctx["cisd"] is False else "reported_confluences_only"
    if trigger=="both_absent_declared":violations.append("both_ifvg_cisd_absent")
    else:unresolved.append("exact_trigger_not_certified")
    from fede_local_journal_store import encode
    return dict(window=window,window_status=ws,news_status=news_status,news=news,
        bias_status=bias,trigger_status=trigger,context_sha256=digest(encode(ctx)),violations=violations,unresolved=unresolved)

def review(*,store,day,as_of,risk_base,coverage,contexts):
    """Latest supplied journal revisions on one civil NY date; not actual account coverage.
    Explicitly scoped comparison base, never infer account equity or net-loss budget.
    """
    if type(day) is not date:raise ValueError("NY civil date required")
    cut=stamp(as_of)
    if day>cut.astimezone(NY).date():raise ValueError("Future journal day")
    shape(risk_base,{"usd","known_at","evidence_ref","account_scope"},"risk base")
    base=exact_number(risk_base["usd"],"declared daily comparison base")
    if base<=0 or stamp(risk_base["known_at"])>cut:raise ValueError("Invalid daily comparison base")
    ident(risk_base["evidence_ref"]);ident(risk_base["account_scope"])
    shape(coverage,{"all_entries_reported","known_at","evidence_ref","account_scope"},"daily coverage")
    if coverage["account_scope"]!=risk_base["account_scope"] or stamp(coverage["known_at"])>cut:
        raise ValueError("Daily coverage scope or clock mismatch")
    ident(coverage["evidence_ref"]);tri(coverage["all_entries_reported"])
    if not isinstance(contexts,dict):raise ValueError("Explicit trade context map required")
    rows=[];trades=[];ids=set()
    for row in store.list_records():
        raw=row["input"]
        if raw["day"]!=day.isoformat():continue
        if stamp(raw["as_of"])>cut:raise ValueError("Latest journal revision after cutoff; retrospective audit only")
        canonical_raw,_=verified_payload(decode(raw))
        if raw!=canonical_raw:raise ValueError("Journal input not canonical")
        rows.append(dict(session=raw["session"],revision=row["revision"],row_hash=row["row_hash"],reported_status=raw["status"]))
        for trade in raw["trades"]:
            tid=ident(trade["trade_id"]);entry=stamp(trade["entry_fill"]["at"])
            if tid in ids:raise ValueError("Duplicate supplied trade identity")
            ids.add(tid)
            if stamp(risk_base["known_at"])>entry:raise ValueError("Comparison base known after supplied entry")
            amount=None if trade["planned_risk_usd"] is None else exact_number(trade["planned_risk_usd"],"planned risk")
            p=None if amount is None else amount/base*100
            ctx=audit_context(entry,contexts.get(tid))
            trades.append(dict(trade_id=tid,entry_at=entry.isoformat(),session=raw["session"],row_hash=row["row_hash"],
                planned_risk_usd=None if amount is None else str(amount),
                planned_risk_percent=None if p is None else str(p),
                risk_status="unresolved" if p is None else "above_half_percent" if p>Fraction(1,2) else "below_half_percent" if p<Fraction(1,2) else "matches_half_percent",context=ctx))
    if set(contexts)-ids:raise ValueError("Context has no supplied trade")
    rows.sort(key=lambda r:r["session"]);trades.sort(key=lambda r:(r["entry_at"],r["trade_id"]))
    total=sum((Fraction(t["planned_risk_percent"]) for t in trades if t["planned_risk_percent"] is not None),Fraction(0))
    coverage_reaches_cut=stamp(coverage["known_at"])==cut
    complete=bool(rows) and coverage["all_entries_reported"] is True and coverage_reaches_cut and all(r["reported_status"]!="unresolved" for r in rows)
    missing=sum(t["planned_risk_percent"] is None for t in trades)
    violations=[]
    if len(trades)>2:violations.append("more_than_two_supplied_entries")
    if total>1:violations.append("supplied_planned_risk_exceeds_one_percent")
    for t in trades:
        if t["risk_status"]=="above_half_percent":violations.append("above_half_percent:"+t["trade_id"])
        violations.extend(t["trade_id"]+":"+x for x in t["context"]["violations"])
    from fede_local_journal_store import encode
    body=dict(format="fede_day31_plan_review/v1",source_scope=SCOPE,source_ids=list(SOURCE_IDS),
        day=day.isoformat(),as_of=cut.isoformat(),account_scope=risk_base["account_scope"],risk_base_sha256=digest(encode(risk_base)),
        coverage_sha256=digest(encode(coverage)),coverage_declared_at_cut=coverage_reaches_cut,
        declared_complete_scope=complete,rows=rows,trades=trades,
        supplied_entry_count=len(trades),known_planned_risk_percent=str(total),missing_risk_entries=missing,
        daily_risk_status="above_limit_on_supplied_records" if total>1 else "within_limit_on_declared_scope" if complete and not missing else "unresolved",
        daily_count_status="above_limit_on_supplied_records" if len(trades)>2 else "within_limit_on_declared_scope" if complete else "unresolved",
        violations=violations,actual_trade_count=None,account_authenticated=False,coverage_authenticated=False,
        risk_base_authenticated=False,source_risk_base_formula_confirmed=False,source_grade_classifier_confirmed=False,
        source_plan_certified=False,applies_to_2026=False,execution_authorized=False,trade_signal=False)
    return dict(body,review_sha256=digest(body))

def main():
    import argparse,json
    from pathlib import Path
    from fede_local_journal_store import JournalStore
    from fede_local_journal_backup import write_new
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("db",type=Path);p.add_argument("request",type=Path);p.add_argument("--output",type=Path)
    a=p.parse_args()
    if not a.db.is_file():p.error("Existing journal required")
    q=json.loads(a.request.read_text(encoding="utf-8-sig"));q["day"]=date.fromisoformat(q["day"])
    with JournalStore(a.db) as store:r=review(store=store,**q)
    text=canonical(r)
    if a.output:write_new(a.output,text.encode("utf-8"))
    else:print(text)
if __name__=="__main__":main()
