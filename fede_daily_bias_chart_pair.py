"""Two separate causal HTF chart pages for the F01 review; no bias inferred."""
from pathlib import Path
from html import escape
import json
import pandas as pd

ROOT=Path(__file__).resolve().parent
DATA=ROOT/"data/derived/fede_full_session"
REPORTS=ROOT/"reports"
OUT=REPORTS/"fede_daily_bias_chart_pair"
PANELS=((1380,20),(240,30),(60,36),(15,36))


def select(frame,cutoff,tf,n):
    cut=pd.Timestamp(cutoff)
    if cut.tzinfo is None:
        raise ValueError("aware cutoff required")
    ends=pd.to_datetime(frame.bucket_end,utc=True)
    lasts=pd.to_datetime(frame.actual_last_timestamp,utc=True)
    starts=pd.to_datetime(frame.timestamp,utc=True)
    mask=(ends<=cut)&(lasts<cut)&frame.complete.eq(True)
    if tf!=1380:
        mask &= (ends-starts)==pd.Timedelta(minutes=tf)
    past=frame.loc[mask].copy().assign(_end=ends.loc[mask]).sort_values("_end")
    if past.bucket_end.duplicated().any():
        raise ValueError("duplicate bar")
    rows=past.tail(n)
    if rows.empty:
        raise ValueError("no completed history")
    return [dict(start=pd.Timestamp(r.timestamp).isoformat(),end=pd.Timestamp(r.bucket_end).isoformat(),
                 open=float(r.open),high=float(r.high),low=float(r.low),close=float(r.close)) for r in rows.itertuples()]


def weekly_observed(frame,cutoff,trading_date,n=20):
    """Aggregate prior observed ISO weeks, not a claim of exchange calendar completeness."""
    cut=pd.Timestamp(cutoff)
    if cut.tzinfo is None:
        raise ValueError("aware cutoff required")
    day=pd.Timestamp(trading_date)
    iso=day.isocalendar()
    current=f"{iso.year}-W{iso.week:02d}"
    prior=frame.loc[frame.week_key<current].copy()
    if prior.empty or prior.trading_date.duplicated().any():
        raise ValueError("missing or duplicate weekly history")
    prior["_end"]=pd.to_datetime(prior.bucket_end,utc=True)
    prior["_last"]=pd.to_datetime(prior.actual_last_timestamp,utc=True)
    if not (prior.complete.eq(True)&(prior["_end"]<=cut)&(prior["_last"]<cut)).all():
        raise ValueError("incomplete or future observed prior week")
    rows=[]
    for key,g in prior.sort_values("_end").groupby("week_key",sort=True):
        rows.append(dict(start=pd.Timestamp(g.timestamp.iloc[0]).isoformat(),
            end=pd.Timestamp(g.bucket_end.iloc[-1]).isoformat(),open=float(g.open.iloc[0]),
            high=float(g.high.max()),low=float(g.low.min()),close=float(g.close.iloc[-1]),
            observed_sessions=len(g),week_key=key))
    return rows[-n:]


def svg(rows,label):
    w,h=900,220
    lo=min(r["low"] for r in rows); hi=max(r["high"] for r in rows)
    pad=max((hi-lo)*0.05,0.25); lo-=pad; hi+=pad
    y=lambda price:20+(hi-price)/(hi-lo)*162
    dx=810/len(rows)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">',
           '<rect width="900" height="220" fill="#f8fafc"/>']
    for level in (lo+pad,(lo+hi)/2,hi-pad):
        v=y(level)
        parts.append(f'<line x1="10" x2="825" y1="{v:.2f}" y2="{v:.2f}" stroke="#d9e1e8"/><text x="830" y="{v+4:.2f}" font-size="11">{level:.2f}</text>')
    for i,r in enumerate(rows):
        x=10+(i+.5)*dx
        color="#18866b" if r["close"]>=r["open"] else "#c65353"
        top=min(y(r["open"]),y(r["close"]))
        body=max(1,abs(y(r["open"])-y(r["close"])))
        parts.append(f'<g><title>{escape(r["start"])} to {escape(r["end"])} O {r["open"]} H {r["high"]} L {r["low"]} C {r["close"]}</title><line x1="{x:.2f}" x2="{x:.2f}" y1="{y(r["high"]):.2f}" y2="{y(r["low"]):.2f}" stroke="{color}"/><rect x="{x-dx*.3:.2f}" y="{top:.2f}" width="{dx*.6:.2f}" height="{body:.2f}" fill="{color}"/></g>')
    parts.append(f'<text x="10" y="208" font-size="11">{escape(rows[0]["start"][:16])}</text><text x="820" y="208" text-anchor="end" font-size="11">{escape(rows[-1]["end"][:16])}</text></svg>')
    return "".join(parts)


def page(event,stage,cut,panels):
    body="".join(f"<h2>{label}</h2>"+(f"<p>Semanas previas observadas: {len(rows)}; primera {rows[0]['observed_sessions']} sesiones; no se certifica calendario completo. Semana actual excluida.</p>" if label=="weekly" else "")+svg(rows,label) for label,rows in panels.items())
    return '<!doctype html><html lang="es"><meta charset="utf-8"><title>F01 Daily Bias</title><style>body{font:16px Arial;max-width:1050px;margin:24px auto;padding:12px;color:#182536}svg{width:100%;height:auto}h2{font-size:18px}</style>'+f'<h1>F01 | {escape(event)} | {stage}</h1><p>Corte: {escape(cut)} ET. Velas completas; escala por panel, huecos de sesion comprimidos. No se muestra el resultado futuro.</p>'+body+'<h2>Preguntas de revision</h2><p>Contexto semanal/diario, estructura 4H/1H, liquidez externa relevante, POI y razon del sesgo. No se selecciona direccion automaticamente.</p></html>'


def main():
    rows=json.loads((REPORTS/"fede_daily_bias_priority_review_2026-12-03.json").read_text())
    frames={tf:pd.read_parquet(DATA/f"MNQ_{tf}m.parquet") for tf,_ in PANELS}
    daily_context=pd.read_parquet(DATA/"MNQ_daily_context.parquet")
    OUT.mkdir(exist_ok=True)
    result=[]
    for row in rows:
        date=row["event_id"].split("|")[0]
        for stage,cut in (("prewindow",row["prewindow_at"]),("decision",row["decision_at"])):
            weekly=weekly_observed(daily_context,cut,date)
            latest=weekly[-1]
            if [latest[k] for k in ("open","high","low","close")]!=row["prior_week"]:
                raise ValueError("weekly reference does not reconcile")
            panels={"weekly":weekly}
            panels.update({("daily" if tf==1380 else str(tf)+"m"):select(frames[tf],cut,tf,n) for tf,n in PANELS})
            name=f"{date}_{stage}.html"
            (OUT/name).write_text(page(row["event_id"],stage,cut,panels),encoding="utf-8")
            result.append(dict(event_id=row["event_id"],stage=stage,cutoff=cut,chart=name,panels=panels,manual_bias=None))
    (OUT/"evidence.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    # Decision pages not linked from prewindow pages; separate index sections.
    links="".join(f'<h2>{stage}</h2>'+''.join(f'<p><a href="{r["chart"]}">{r["event_id"].split("|")[0]}</a></p>' for r in result if r["stage"]==stage) for stage in ("prewindow","decision"))
    (OUT/"index.html").write_text('<!doctype html><html><meta charset="utf-8"><title>F01</title><h1>Daily Bias causal chart review</h1><p>Review prewindow before decision.</p>'+links,encoding="utf-8")
    print("pages",len(result),"panels",sum(len(r["panels"]) for r in result))
    for r in result:
        if r["event_id"].startswith("2026-10-07"):
            print(r["stage"],[(k,v[-1]["end"],v[-1]["close"]) for k,v in r["panels"].items()])
if __name__=="__main__":
    main()
