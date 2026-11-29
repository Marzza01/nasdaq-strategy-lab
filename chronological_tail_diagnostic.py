"""Chronological tail diagnostic for frozen MNQ proxy ledgers.

This is not a genuine untouched holdout: the source sample and proxies have
already been inspected during prior research. No parameters are optimized.
"""
from pathlib import Path
from statistics import mean,median
from math import isfinite
import hashlib,json,csv
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"reports/amt_ohlcv_multiday_132.json"
OUT=ROOT/"reports"
NAMES={"A_migration_breakout":"Fabio migration","A_value_rejection":"Fabio rejection",
       "B_refined_baseline":"Fede IFVG proxy","C_migration_context":"Hybrid migration",
       "C_rejection_context":"Hybrid rejection"}
def max_dd(values):
    equity=peak=dd=0.0
    for x in values:
        equity+=x;peak=max(peak,equity);dd=max(dd,peak-equity)
    return round(dd,2)
def summarize(sessions,extra_cost=0.0):
    if not sessions or not isfinite(extra_cost) or extra_cost<0: raise ValueError("invalid input")
    dates=[s["date"] for s in sessions]
    if dates!=sorted(set(dates)): raise ValueError("sessions must be unique and chronological")
    trades=[];daily=[];gross_win=gross_loss=0.0
    for s in sessions:
        raw=[float(t["net"]) for t in s["ledger"]]
        if len(raw)!=s["trades"] or any(not isfinite(x) for x in raw) or abs(sum(raw)-s["net_usd"])>1e-6:
            raise ValueError("session ledger mismatch")
        net=[x-extra_cost for x in raw]
        trades.extend(net)
        gross_win+=sum(x for x in net if x>0)
        gross_loss+=-sum(x for x in net if x<0)
        daily.append(round(sum(net),2))
    net_total=round(sum(trades),2)
    return {
        "sessions":len(sessions),"start":dates[0],"end":dates[-1],
        "trades":len(trades),"net_usd":net_total,
        "mean_session_usd":round(mean(daily),2),
        "median_session_usd":round(median(daily),2),
        "mean_trade_usd":round(mean(trades),2) if trades else None,
        "win_rate_pct":round(100*sum(x>0 for x in trades)/len(trades),2) if trades else None,
        "profit_factor":round(gross_win/gross_loss,3) if gross_loss else None,
        "positive_sessions":sum(x>0 for x in daily),
        "negative_sessions":sum(x<0 for x in daily),
        "flat_sessions":sum(x==0 for x in daily),
        "inactive_sessions":sum(s["trades"]==0 for s in sessions),
        "daily_max_drawdown_usd":max_dd(daily),
        "trade_closed_max_drawdown_usd":max_dd(trades),
        "best_session_usd":max(daily),"worst_session_usd":min(daily),
    }
def analyze(source,train_fraction=0.8):
    if not 0.5<=train_fraction<=0.9: raise ValueError("split fraction outside supported range")
    if source.get("sessions")!=132 or source.get("execution",{}).get("instrument")!="MNQ":
        raise ValueError("unexpected baseline source")
    ledgers=source["ledgers"]
    if len(ledgers)!=5: raise ValueError("expected five frozen variants")
    date_lists=[[x["date"] for x in rows] for rows in ledgers.values()]
    if any(x!=date_lists[0] for x in date_lists[1:]): raise ValueError("variants do not share identical dates")
    dates=date_lists[0];cut=int(len(dates)*train_fraction)
    if cut<=0 or cut>=len(dates): raise ValueError("empty partition")
    results={}
    for key,rows in ledgers.items():
        train=rows[:cut];tail=rows[cut:]
        results[key]={
            "name":NAMES[key],"train":summarize(train),
            "tail":summarize(tail),"tail_plus_1_usd_per_trade":summarize(tail,1),
            "tail_plus_2_usd_per_trade":summarize(tail,2),
        }
        full=summarize(rows)
        source_summary=source["summary"][key]
        if full["trades"]!=source_summary["trades"] or abs(full["net_usd"]-source_summary["net_usd"])>1e-6:
            raise ValueError("full sample does not reconcile to frozen summary")
    return {"status":"chronological_tail_diagnostic_not_untouched_oos",
        "source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "source_sessions":len(dates),"train_sessions":cut,"tail_sessions":len(dates)-cut,
        "split_date_first_tail":dates[cut],"split_date_last_train":dates[cut-1],
        "split_fraction":train_fraction,
        "execution_assumptions":source["execution"],
        "interpretation":"The sample and strategies were previously inspected. The tail partition is a chronology diagnostic, not an untouched out-of-sample validation. No parameters were selected or changed.",
        "results":results}
def write(report):
    OUT.mkdir(exist_ok=True)
    (OUT/"chronological_tail_diagnostic_2026-11-29.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    fields=["model","period","sessions","start","end","trades","net_usd","mean_session_usd","median_session_usd","mean_trade_usd","win_rate_pct","profit_factor","positive_sessions","negative_sessions","flat_sessions","inactive_sessions","daily_max_drawdown_usd","trade_closed_max_drawdown_usd","best_session_usd","worst_session_usd"]
    with (OUT/"chronological_tail_diagnostic_2026-11-29.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for key,v in report["results"].items():
            for period in ("train","tail","tail_plus_1_usd_per_trade","tail_plus_2_usd_per_trade"):
                w.writerow(dict(model=v["name"],period=period,**v[period]))
    lines=["# Chronological tail diagnostic - 2026-11-29","",
        f"- Source sessions: {report['source_sessions']}",
        f"- Train partition: {report['train_sessions']} sessions through {report['split_date_last_train']}",
        f"- Chronological tail: {report['tail_sessions']} sessions from {report['split_date_first_tail']} through {report['split_date_last_tail'] if 'split_date_last_tail' in report else report['results'][next(iter(report['results']))]['tail']['end']}",
        "- Instrument: MNQ, frozen proxy baseline; costs from source execution assumptions.","",
        "**Critical limitation:** this is not an untouched out-of-sample test. The sample and variants were previously inspected. No rules or parameters were optimized or changed.","",
        "| Variant | Train net | Tail net | Tail avg/day | Tail PF | Tail DD daily | Tail +$1/trade | Tail +$2/trade |",
        "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for v in report["results"].values():
        lines.append(f"| {v['name']} | {v['train']['net_usd']:.2f} | {v['tail']['net_usd']:.2f} | {v['tail']['mean_session_usd']:.2f} | {v['tail']['profit_factor']} | {v['tail']['daily_max_drawdown_usd']:.2f} | {v['tail_plus_1_usd_per_trade']['net_usd']:.2f} | {v['tail_plus_2_usd_per_trade']['net_usd']:.2f} |")
    lines += ["","## Reading the result","",
        "- Inactive sessions remain in the daily average denominator.",
        "- Daily drawdown uses session-end realized P&L and does not capture intraday heat.",
        "- Trade closed drawdown is calculated in ledger order, starting at zero.",
        "- Cost stress deducts the additional amount from every executed trade, including losers.",
        "- These are historical proxy variants; this does not validate the full Fede B-2026, Fabio's source strategy, or the hybrid as deployed.",
        "- No live data, paper orders, broker connection, or money was used."]
    (OUT/"CHRONOLOGICAL_TAIL_DIAGNOSTIC_2026-11-29.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
def main():
    source=json.loads(SOURCE.read_text(encoding="utf-8"))
    report=analyze(source);write(report)
    print("SPLIT",report["train_sessions"],report["tail_sessions"],report["split_date_first_tail"])
    for k,v in report["results"].items():
        print(k,"TRAIN",v["train"]["net_usd"],"TAIL",v["tail"]["net_usd"],
              "AVG",v["tail"]["mean_session_usd"],"PF",v["tail"]["profit_factor"],
              "COST+1",v["tail_plus_1_usd_per_trade"]["net_usd"],
              "COST+2",v["tail_plus_2_usd_per_trade"]["net_usd"])
if __name__=="__main__":main()
