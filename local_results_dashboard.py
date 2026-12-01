"""Offline read-only dashboard. Frozen MNQ baseline and separate NQ replays."""
from pathlib import Path
from html import escape
from math import isfinite
from statistics import mean
import json,csv
from fede_b2026_bracket_replay import readiness
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/"reports/amt_ohlcv_multiday_132.json"
OUT=ROOT/"local_replay_runs"
NAMES={"A_migration_breakout":"Proxy A - migracion OHLCV","A_value_rejection":"Proxy A - rechazo OHLCV",
       "B_refined_baseline":"Proxy B - IFVG","C_migration_context":"Proxy C - migracion",
       "C_rejection_context":"Proxy C - rechazo"}
EXPECTED={"A_migration_breakout":(827,-4526),"A_value_rejection":(699,-2929),
          "B_refined_baseline":(518,-5145.5),"C_migration_context":(61,-485.5),
          "C_rejection_context":(21,18)}
def money(x):
    return ("-" if x<0 else "")+chr(36)+format(abs(x),",.2f")
def summarize(sessions,extra_cost=0):
    if not sessions or not isfinite(extra_cost) or extra_cost<0:
        raise ValueError("invalid sessions or costs")
    dates=[s["date"] for s in sessions]
    if dates!=sorted(set(dates)): raise ValueError("dates not unique and chronological")
    daily=[]; trades=[]; equity=peak=drawdown=0
    for s in sessions:
        raw=[float(t["net"]) for t in s["ledger"]]
        if not all(isfinite(x) for x in raw) or len(raw)!=s["trades"] or abs(sum(raw)-s["net_usd"])>1e-6:
            raise ValueError("ledger does not reconcile")
        adjusted=[x-extra_cost for x in raw]
        for x in adjusted:
            equity+=x; peak=max(peak,equity); drawdown=max(drawdown,peak-equity)
        trades.extend(adjusted)
        daily.append(dict(date=s["date"],trades=len(raw),net=round(sum(adjusted),2),cumulative=round(equity,2)))
    wins=sum(x for x in trades if x>0); losses=-sum(x for x in trades if x<0)
    return dict(sessions=len(daily),trades=len(trades),net=round(equity,2),
        avg_day=mean(d["net"] for d in daily),avg_trade=mean(trades) if trades else None,
        profitable=sum(d["net"]>0 for d in daily),losing=sum(d["net"]<0 for d in daily),
        flat=sum(d["net"]==0 for d in daily),inactive=sum(d["trades"]==0 for d in daily),
        drawdown=round(drawdown,2),pf=wins/losses if losses else None,daily=daily)
def build_baselines(source):
    if source["sessions"]!=132 or source["execution"]["instrument"]!="MNQ" or set(source["ledgers"])!=set(EXPECTED):
        raise ValueError("unexpected baseline identity")
    results={}; common_dates=None
    for k,sessions in source["ledgers"].items():
        m=summarize(sessions)
        if (m["trades"],m["net"])!=EXPECTED[k] or m["sessions"]!=132:
            raise ValueError(f"frozen baseline mismatch: {k}")
        dates=[d["date"] for d in m["daily"]]
        if common_dates is not None and dates!=common_dates: raise ValueError("different calendars")
        common_dates=dates
        if abs(m["drawdown"]-source["summary"][k]["closed_trade_drawdown_usd"])>1e-6:
            raise ValueError("drawdown mismatch")
        m["stress"]=summarize(sessions,1)["net"]; results[k]=m
    return results
def local_runs(root):
    runs=[]
    for p in sorted(root.glob("*/report.json")):
        d=json.loads(p.read_text(encoding="utf-8"))
        if d.get("status")!="historical_proxy_replay_not_live_not_holdout":
            raise ValueError(f"unknown replay type: {p.parent.name}")
        if set(d["models"])!={"A","B","C"}: raise ValueError("invalid local models")
        for b in d["models"].values():
            vals=[float(t["net"]) for t in b["ledger"]]
            if not all(isfinite(x) for x in vals) or len(vals)!=b["trades"] or abs(sum(vals)-b["net_usd"])>1e-6:
                raise ValueError("local replay ledger mismatch")
        runs.append((p.parent.name,d))
    return runs
def chart(daily):
    values=[0]+[d["cumulative"] for d in daily]
    low=min(values); high=max(values); span=max(high-low,1)
    y=lambda v: 12+116*(high-v)/span
    points=" ".join(f"{12+i*696/(len(values)-1):.2f},{y(v):.2f}" for i,v in enumerate(values))
    return (f'<svg viewBox="0 0 720 140" role="img" aria-label="Curva de PnL acumulado">'
        f'<line x1="12" x2="708" y1="{y(0):.2f}" y2="{y(0):.2f}" stroke="#64748b" stroke-dasharray="4 4"/>'
        f'<polyline points="{points}" fill="none" stroke="#2563eb" stroke-width="2.5"/></svg>'
        f'<small>Escala propia: {money(low)} a {money(high)} | {daily[0]["date"]} a {daily[-1]["date"]}</small>')
def render(models,runs,gate,tail=None):
    h=['<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
       '<title>NASDAQ Strategy Lab - Panel local</title><style>body{font:15px system-ui;background:#f1f5f9;color:#172033;margin:0}main{max-width:1150px;margin:auto;padding:24px}section{background:white;border:1px solid #cbd5e1;border-radius:12px;padding:18px;margin:16px 0}h1,h2{margin-top:0}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:9px;text-align:right;border-bottom:1px solid #e2e8f0}td:first-child,th:first-child{text-align:left}th{background:#e2e8f0}small{color:#475569}.scroll{overflow:auto}.neg{color:#b91c1c}.pos{color:#166534}svg{width:100%;max-width:720px}summary{cursor:pointer;font-weight:600;padding:12px 0}</style><main>',
       '<h1>NASDAQ Strategy Lab</h1><p><b>Solo investigacion historica. Sin feed en vivo ni dinero real.</b> Proxies experimentales, no estrategias verificadas.</p>',
       '<section><h2>Proxies congelados: 132 sesiones MNQ (no estrategias originales)</h2><p>1 MNQ, comision $1.50 por vuelta, deslizamiento 0.25 puntos por lado. Promedio diario incluye dias sin operaciones. Drawdown de operaciones cerradas, no intratrade.</p><div class="scroll"><table><tr><th>Modelo</th><th>Trades</th><th>Neto</th><th>Media / sesion</th><th>PF</th><th>DD cerrado</th><th>Neto con $1 adicional/trade</th></tr>']
    for k,m in models.items():
        pf=f"{m['pf']:.3f}" if m["pf"] is not None else "N/D"
        cls="pos" if m["net"]>0 else "neg"
        h.append(f'<tr><td>{NAMES[k]}</td><td>{m["trades"]}</td><td class="{cls}">{money(m["net"])}</td><td>{money(m["avg_day"])}</td><td>{pf}</td><td>{money(m["drawdown"])}</td><td>{money(m["stress"])}</td></tr>')
    h.append('</table></div><p><a href="baseline_daily.csv">Exportacion diaria CSV</a></p></section>')
    for k,m in models.items():
        h.append(f'<section><h2>{NAMES[k]}</h2><p>Sesiones positivas: {m["profitable"]} | negativas: {m["losing"]} | neutras: {m["flat"]} | sin trades: {m["inactive"]}</p>{chart(m["daily"])}<details><summary>Resultados por fecha</summary><div class="scroll"><table><tr><th>Fecha</th><th>Trades</th><th>Neto</th><th>Acumulado</th></tr>')
        h.extend(f'<tr><td>{escape(d["date"])}</td><td>{d["trades"]}</td><td>{money(d["net"])}</td><td>{money(d["cumulative"])}</td></tr>' for d in m["daily"])
        h.append('</table></div></details></section>')
    if tail:
        h.append('<section><h2>Diagnostico cronologico: tramo inicial vs tramo final</h2>')
        h.append(f'<p>{tail["train_sessions"]} sesiones iniciales frente a {tail["tail_sessions"]} sesiones finales. No es un holdout intacto: los datos y variantes ya fueron examinados.</p><div class="scroll"><table><tr><th>Variante</th><th>Inicial neto</th><th>Final neto</th><th>Media final/dia</th><th>PF final</th><th>Final +$1/trade</th></tr>')
        for k,v in tail["results"].items():
            pf=v["tail"]["profit_factor"]
            pf_text=f"{pf:.3f}" if pf is not None else "N/D"
            h.append(f'<tr><td>{escape(v["name"])}</td><td>{money(v["train"]["net_usd"])}</td><td>{money(v["tail"]["net_usd"])}</td><td>{money(v["tail"]["mean_session_usd"])}</td><td>{pf_text}</td><td>{money(v["tail_plus_1_usd_per_trade"]["net_usd"])}</td></tr>')
        h.append('</table></div><p>Diagnostico historico, no evidencia de rentabilidad futura. No se ajustaron reglas.</p></section>')
    h.append('<section><h2>Replays locales NQ (separados del MNQ)</h2><p>Sesiones conocidas, repetibles. No se suman ejecuciones repetidas ni libros independientes. DD estimado intratrade, no comparable directamente con DD cerrado anterior.</p>')
    if not runs: h.append('<p>Sin ejecuciones locales.</p>')
    for name,d in runs:
        h.append(f'<h3>{escape(name)} | {escape(d["date"])}</h3><div class="scroll"><table><tr><th>Modelo</th><th>Trades</th><th>Neto</th><th>DD estimado</th><th>Saldo virtual</th></tr>')
        for k,b in d["models"].items():
            h.append(f'<tr><td>{k}</td><td>{b["trades"]}</td><td>{money(b["net_usd"])}</td><td>{money(b["max_estimated_equity_drawdown"])}</td><td>{money(b["closing_virtual_balance"])}</td></tr>')
        h.append('</table></div>')
    h.append(f'</section><section><h2>Fede B-2026: puerta de validacion</h2><p>{escape(gate["status"])}</p><p>No hay backtest historico de la version completa. Fabio: solo una sesion de ticks; Mixto: modelos individuales sin validar. Consola: ABRIR_REVISION_FEDE_B2026.cmd.</p></section></main></html>')
    return "\n".join(h)
def main():
    source=json.loads(SOURCE.read_text(encoding="utf-8"))
    models=build_baselines(source); runs=local_runs(OUT)
    tail_path=ROOT/"reports/chronological_tail_diagnostic_2026-11-29.json"
    tail=json.loads(tail_path.read_text(encoding="utf-8")) if tail_path.exists() else None
    page=render(models,runs,readiness(),tail)
    OUT.mkdir(exist_ok=True)
    with (OUT/"baseline_daily.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["model","date","trades","net","cumulative"]);w.writeheader()
        for k,m in models.items(): w.writerows(dict(model=k,**d) for d in m["daily"])
    (OUT/"dashboard.html").write_text(page,encoding="utf-8")
    print("DASHBOARD",OUT/"dashboard.html","BASELINES",len(models),"LOCAL_RUNS",len(runs))
    for k,m in models.items(): print(k,m["net"],round(m["avg_day"],2),m["inactive"],m["drawdown"],m["stress"])
if __name__=="__main__": main()
