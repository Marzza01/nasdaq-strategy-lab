"""Quarantined ORB geometry vs prior value, not IVB or a trading rule."""
from pathlib import Path
import argparse,hashlib,json
import pandas as pd
from fabio_syncster_sample_audit import FILES,OUT as AUDIT
from fabio_syncster_composite_context import OUT as COMPOSITES,interval,partition
from fabio_syncster_profile_sensitivity import profile
from fabio_syncster_auction_episodes import observe

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"reports/fabio_syncster_opening_context_2026-12-03.json"

def review(raw,date,duration,prior,cut_minutes=90):
    if duration not in (15,30,60) or cut_minutes<duration:raise ValueError("invalid interval")
    if raw.symbol.nunique()!=1 or raw.symbol.iloc[0]!="NQ":raise ValueError("single NQ required")
    x,cut=interval(raw,date,cut_minutes)
    a,end=interval(x,date,duration)
    if pd.Timestamp(prior["reference_available_at"])>=a.ts.min():raise ValueError("future reference")
    h=float(a.price.max());l=float(a.price.min())
    post=x.loc[x.ts>=end]
    p=profile(a)
    refs=prior["published_rows"]
    def first(side):
        y=post.loc[post.price>h] if side=="above" else post.loc[post.price<l]
        return y.ts.min().isoformat() if not y.empty else None
    o=observe(post,dict(val=l,vah=h)) if not post.empty else None
    rows=[]
    if o:
        for z in o["minutes"]:
            if z["close_side"] in ("above","below"):
                rows.append(dict(available_at=z["available_at"],side=z["close_side"],same_side_volume=z["volume"][z["close_side"]],total_volume=sum(z["volume"].values())))
    first_closes={s:next((z["available_at"] for z in rows if z["side"]==s),None) for s in ("above","below")}
    return dict(target=date,prior_dates=prior["prior_dates"],duration=duration,available_at=end.isoformat(),cutoff=cut.isoformat(),
        high=h,low=l,range_points=h-l,opening=p,opening_vs_last=partition(a,refs["daily"][-1]),opening_vs_composite=partition(a,refs["composite"]),
        first_observed_print_above=first("above"),first_observed_print_below=first("below"),first_closed_minute_outside=first_closes,
        outside_close_counts=o["close_counts"] if o else {},return_inside_range=o["return_inside"] if o else [],
        ambiguous_side_minutes=o["ambiguous_side_minutes"] if o else 0,post_volume=o["volume"] if o else {},
        ivb_bias=None,ivb_protection=None,ivb_projection=None,manual_acceptance=None,eligible_for_backtest=False)

def main(root):
    hashes={f["file"]:f["sha256"] for f in json.loads(AUDIT.read_text())["files"]}
    frames=[]
    for name in FILES:
        if name.startswith("NQ_"):
            p=Path(root)/name
            if hashlib.sha256(p.read_bytes()).hexdigest()!=hashes[name]:raise ValueError("source hash mismatch")
            frames.append(pd.read_parquet(p))
    raw=pd.concat(frames,ignore_index=True)
    rows=[review(raw,c["target"],d,c) for c in json.loads(COMPOSITES.read_text())["rows"] for d in (15,30,60)]
    OUT.write_text(json.dumps(dict(rows=rows,quarantined=True,approved_for_delta=False,source_validated=False,eligible_for_backtest=False),indent=2)+chr(10),encoding="utf-8")
    for r in rows:print(r["target"],len(r["prior_dates"]),r["duration"],r["range_points"],r["first_closed_minute_outside"],r["outside_close_counts"],len(r["return_inside_range"]),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root");a=p.parse_args();main(a.root)
