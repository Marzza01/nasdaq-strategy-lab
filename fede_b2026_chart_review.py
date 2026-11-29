"""Generate dependency-light SVG review charts for priority B-2026 candidates."""
from pathlib import Path
from html import escape
import pandas as pd

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DERIVED = ROOT / "data" / "derived" / "fede_full_session"
OUT = REPORTS / "fede_b2026_chart_review"


def svg_chart(event, bars, alternative_target=None, micro_target=None):
    width, height = 1400, 760
    left, right, top, bottom = 100, 35, 85, 95
    plot_w, plot_h = width-left-right, height-top-bottom
    lo = min(float(bars.low.min()), float(event.fvg_lower), float(event.level_price),
             float(event.candidate_target_price), float(event.inversion_close),
             float(alternative_target.target_proxy_price) if alternative_target is not None else float(event.inversion_close),
             float(micro_target.target_proxy_price) if micro_target is not None else float(event.inversion_close))
    hi = max(float(bars.high.max()), float(event.fvg_upper), float(event.level_price),
             float(event.candidate_target_price), float(event.inversion_close),
             float(alternative_target.target_proxy_price) if alternative_target is not None else float(event.inversion_close),
             float(micro_target.target_proxy_price) if micro_target is not None else float(event.inversion_close))
    pad = max((hi-lo)*.08, .5)
    lo -= pad
    hi += pad

    def y(v):
        return top + (hi-float(v))/(hi-lo)*plot_h

    n = len(bars)
    step = plot_w/max(n, 1)
    candle_w = max(2.0, min(10.0, step*.62))
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             f'<text x="{left}" y="35" font-size="22" font-family="Arial" font-weight="bold">B-2026 manual review | {escape(str(event.trading_date))} | {escape(str(event.window))} | {int(event.candidate_timeframe_minutes)}m</text>',
             f'<text x="{left}" y="60" font-size="13" font-family="Arial" fill="#555">MNQ 1-minute bars around IFVG; review aid only, not a signal or trade</text>']
    # Horizontal price grid and labels.
    for j in range(7):
        v = lo + (hi-lo)*j/6
        yy = y(v)
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="#e5e7eb"/>')
        parts.append(f'<text x="{left-12}" y="{yy+4:.1f}" text-anchor="end" font-size="12" font-family="Arial" fill="#444">{v:.2f}</text>')

    # Reference zones and price levels.
    fy1, fy2 = y(event.fvg_upper), y(event.fvg_lower)
    parts.append(f'<rect x="{left}" y="{min(fy1,fy2):.1f}" width="{plot_w}" height="{abs(fy2-fy1):.1f}" fill="#f59e0b" opacity=".22"/>')
    levels = [
        (event.level_price, f"Swept {event.level_name}", "#7c3aed", "7 5"),
        (event.inversion_close, "IFVG inversion close", "#2563eb", "3 4"),
        (event.candidate_target_price, f"Target proxy {event.candidate_target_name}", "#6b7280", "2 5"),
    ]
    if alternative_target is not None:
        levels.append((alternative_target.target_proxy_price,
                       f'2x2 swing proxy {alternative_target.target_proxy_type}', '#0891b2', '8 3'))
    if micro_target is not None:
        levels.append((micro_target.target_proxy_price,
                       f'1x1 micro proxy {micro_target.target_proxy_type}', '#059669', '4 2'))
    for price, label, color, dash in levels:
        yy = y(price)
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="{color}" stroke-width="2" stroke-dasharray="{dash}"/>')
        parts.append(f'<text x="{width-right-5}" y="{yy-5:.1f}" text-anchor="end" font-size="12" font-family="Arial" fill="{color}">{escape(label)} {float(price):.2f}</text>')

    sweep = pd.Timestamp(event.sweep_available_at).tz_convert("UTC")
    ifvg = pd.Timestamp(event.ifvg_available_at).tz_convert("UTC")
    times = pd.to_datetime(bars.timestamp_local, utc=True)
    si = int(times.searchsorted(sweep))
    ii = int(times.searchsorted(ifvg))
    for idx, label, color in [(si, "Sweep available", "#7c3aed"), (ii, "IFVG available", "#2563eb")]:
        if 0 <= idx < n:
            xx = left + (idx+.5)*step
            parts.append(f'<line x1="{xx:.1f}" y1="{top}" x2="{xx:.1f}" y2="{top+plot_h}" stroke="{color}" stroke-width="2" stroke-dasharray="5 4"/>')
            parts.append(f'<text x="{min(xx+5,width-right-120):.1f}" y="{top+18 if idx==si else top+38}" font-size="12" font-family="Arial" fill="{color}">{label}</text>')

    for i, r in enumerate(bars.itertuples()):
        x = left+(i+.5)*step
        color = "#16a34a" if r.close >= r.open else "#dc2626"
        parts.append(f'<line x1="{x:.1f}" y1="{y(r.high):.1f}" x2="{x:.1f}" y2="{y(r.low):.1f}" stroke="{color}" stroke-width="1.4"/>')
        yo, yc = y(r.open), y(r.close)
        body_y, body_h = min(yo,yc), max(abs(yc-yo),1.2)
        parts.append(f'<rect x="{x-candle_w/2:.1f}" y="{body_y:.1f}" width="{candle_w:.1f}" height="{body_h:.1f}" fill="{color}"/>')
    tick_step = max(1, n//10)
    for i in range(0,n,tick_step):
        x=left+(i+.5)*step
        label=pd.Timestamp(bars.iloc[i].timestamp_local).strftime("%H:%M")
        parts.append(f'<text x="{x:.1f}" y="{height-58}" text-anchor="middle" font-size="11" font-family="Arial" fill="#444">{label}</text>')
    parts += [f'<text x="{width/2}" y="{height-20}" text-anchor="middle" font-size="13" font-family="Arial">New York time</text>',
              f'<text x="25" y="{height/2}" transform="rotate(-90 25 {height/2})" text-anchor="middle" font-size="13" font-family="Arial">MNQ price</text>',
              '</svg>']
    return "\n".join(parts)


def main():
    events = pd.read_csv(REPORTS / "fede_b2026_event_review_candidates_132.csv")
    bars = pd.read_parquet(DERIVED / "MNQ_2026_window_bars.parquet")
    alt_path = REPORTS / 'fede_b2026_alternative_liquidity_targets_132.csv'
    alternatives = pd.read_csv(alt_path).set_index('event_id') if alt_path.exists() else pd.DataFrame()
    micro_path = REPORTS / 'fede_b2026_alternative_liquidity_targets_1x1_132.csv'
    micro_targets = pd.read_csv(micro_path).set_index('event_id') if micro_path.exists() else pd.DataFrame()
    bars = bars.copy()
    bars["_utc"] = pd.to_datetime(bars.timestamp_local, utc=True)
    priority = events[events.visual_review_priority != "standard_review"]
    OUT.mkdir(parents=True, exist_ok=True)
    rows=[]
    for _, e in priority.iterrows():
        t=pd.Timestamp(e.ifvg_available_at)
        if t.tzinfo is None: raise ValueError("naive IFVG timestamp")
        t=t.tz_convert("UTC")
        b=bars[(bars.trading_date.astype(str)==str(e.trading_date)) &
               (bars.window==e.window) &
               (bars._utc>=t-pd.Timedelta(minutes=15)) &
               (bars._utc<=t+pd.Timedelta(minutes=20))].sort_values("_utc").copy()
        if b.empty:
            rows.append({"event_id":e.event_id,"status":"no_bars"})
            continue
        name=str(e.event_id).replace("|","_").replace(":","-")+".svg"
        alt = alternatives.loc[e.event_id] if not alternatives.empty and e.event_id in alternatives.index else None
        if alt is not None and alt.get('target_research_status') == 'no_eligible_pre_event_target':
            alt = None
        micro = micro_targets.loc[e.event_id] if not micro_targets.empty and e.event_id in micro_targets.index else None
        if micro is not None and micro.get('target_research_status') == 'no_eligible_pre_event_target':
            micro = None
        (OUT/name).write_text(svg_chart(e,b,alt,micro),encoding="utf-8")
        rows.append({"event_id":e.event_id,"status":"created",
                     "chart_path":str((OUT/name).relative_to(ROOT)),
                     "bar_count":len(b),"manual_review_required":True})
    index=pd.DataFrame(rows)
    index.to_csv(REPORTS/"fede_b2026_priority_chart_index.csv",index=False)
    print(index.to_string(index=False))
    print("CHARTS_CREATED",int((index.status=="created").sum()))


if __name__=="__main__":
    main()
