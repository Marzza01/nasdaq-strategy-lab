"""Outcome-independent chart selection from the full prewindow manifest."""
from pathlib import Path
from hashlib import sha256
import json
import pandas as pd
from fede_daily_bias_chart_pair import select,weekly_observed,page,PANELS

ROOT=Path(__file__).resolve().parent
R=ROOT/"reports"
DATA=ROOT/"data/derived/fede_full_session"
OUT=R/"fede_prewindow_blind_review"
SEED="f01-context-review-2026-12-03-v1"


def choose(frame):
    keys=["trading_date","window","context_available_at","prewindow_context_status"]
    x=frame[keys].copy()
    if x.duplicated(["trading_date","window"]).any():
        raise ValueError("duplicate prewindow")
    x=x.loc[x.prewindow_context_status=="complete"].copy()
    x["rank"]=x.apply(lambda r:sha256((SEED+"|"+r.trading_date+"|"+r.window).encode()).hexdigest(),axis=1)
    result=[]
    for window,g in x.groupby("window",sort=True):
        if len(g)<3:raise ValueError("insufficient prewindows")
        result.extend(g.sort_values("rank").head(3).to_dict("records"))
    if len(result)!=6:raise ValueError("expected two windows")
    return result


def build(pre,frames,daily):
    chosen=choose(pre)
    result=[]
    for i,r in enumerate(chosen,1):
        cut=r["context_available_at"]
        code=f"case_{i:02d}"
        panels={"weekly":weekly_observed(daily,cut,r["trading_date"])}
        panels.update({("daily" if tf==1380 else str(tf)+"m"):select(frames[tf],cut,tf,n) for tf,n in PANELS})
        result.append(dict(case=code,cutoff=cut,window=r["window"],panels=panels,manual_bias=None,source_validated=False))
    return result


def main():
    pre=pd.read_csv(R/"fede_daily_bias_review_264.csv",keep_default_na=False)
    frames={tf:pd.read_parquet(DATA/f"MNQ_{tf}m.parquet") for tf,_ in PANELS}
    daily=pd.read_parquet(DATA/"MNQ_daily_context.parquet")
    rows=build(pre,frames,daily)
    OUT.mkdir(exist_ok=True)
    for r in rows:
        (OUT/(r["case"]+".html")).write_text(page(r["case"],"prewindow",r["cutoff"],r["panels"]),encoding="utf-8")
    (OUT/"index.html").write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>Revision antes de apertura</title><h1>Revision independiente de eventos IFVG</h1><p>Seleccion por hash de fecha/ventana entre 256 contextos completos; tres por ventana. Sin resultados ni eventos posteriores. No es muestra fuera de muestra.</p>'+''.join(f'<p><a href="{r["case"]}.html">{r["case"]} | {r["cutoff"]}</a></p>' for r in rows),encoding="utf-8")
    (OUT/"evidence.json").write_text(json.dumps(dict(seed=SEED,eligible=int(pre.prewindow_context_status.eq("complete").sum()),rows=rows),indent=2)+chr(10),encoding="utf-8")
    print([(r["case"],r["cutoff"]) for r in rows])
if __name__=="__main__":main()
