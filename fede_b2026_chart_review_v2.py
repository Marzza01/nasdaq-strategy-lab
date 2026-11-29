"""Readable B-2026 chart review: local zoom with explicit off-scale targets."""
from pathlib import Path
from html import escape
import json
import pandas as pd
ROOT=Path(__file__).resolve().parent
REPORTS=ROOT/'reports'
DERIVED=ROOT/'data'/'derived'/'fede_full_session'
OUT=REPORTS/'fede_b2026_chart_review_v2'

def local_bounds(event,bars,pad_fraction=.08):
    values=[float(bars.low.min()),float(bars.high.max()),float(event.fvg_lower),float(event.fvg_upper),float(event.level_price),float(event.inversion_close)]
    lo,hi=min(values),max(values);pad=max((hi-lo)*pad_fraction,.5)
    return lo-pad,hi+pad

def level_records(event,alternative_target=None,micro_target=None):
    levels=[
      {'price':float(event.level_price),'label':f'Sweep {event.level_name}','color':'#7c3aed','dash':'7 5'},
      {'price':float(event.inversion_close),'label':'IFVG inversion close','color':'#2563eb','dash':'3 4'},
      {'price':float(event.candidate_target_price),'label':f'Primary target proxy {event.candidate_target_name}','color':'#6b7280','dash':'2 5'}]
    if alternative_target is not None:
      levels.append({'price':float(alternative_target.target_proxy_price),'label':f'2x2 swing proxy {alternative_target.target_proxy_type}','color':'#0891b2','dash':'8 3'})
    if micro_target is not None:
      levels.append({'price':float(micro_target.target_proxy_price),'label':f'1x1 micro proxy {micro_target.target_proxy_type}','color':'#059669','dash':'4 2'})
    return levels

def svg_chart(event,bars,alternative_target=None,micro_target=None):
    width,height=1400,760;left,right,top,bottom=100,35,85,95
    plot_w,plot_h=width-left-right,height-top-bottom
    lo,hi=local_bounds(event,bars)
    def y(price): return top+(hi-float(price))/(hi-lo)*plot_h
    n=len(bars);step=plot_w/max(n,1);candle_w=max(2.0,min(10.0,step*.62))
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">','<rect width="100%" height="100%" fill="white"/>',
      f'<text x="{left}" y="34" font-size="22" font-family="Arial" font-weight="bold">B-2026 visual review | {escape(str(event.trading_date))} | {escape(str(event.window))} | {int(event.candidate_timeframe_minutes)}m</text>',
      f'<text x="{left}" y="59" font-size="13" font-family="Arial" fill="#555">Local price zoom; distant targets are marked off-scale. Review aid only - no automatic labels or trade.</text>']
    for j in range(7):
      price=lo+(hi-lo)*j/6;yy=y(price)
      parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="#e5e7eb"/>')
      parts.append(f'<text x="{left-12}" y="{yy+4:.1f}" text-anchor="end" font-size="12" font-family="Arial" fill="#444">{price:.2f}</text>')
    fy1,fy2=y(event.fvg_upper),y(event.fvg_lower)
    parts.append(f'<rect x="{left}" y="{min(fy1,fy2):.1f}" width="{plot_w}" height="{max(abs(fy2-fy1),1):.1f}" fill="#f59e0b" opacity=".22"/>')
    visible,above,below=[],[],[]
    for level in level_records(event,alternative_target,micro_target):
      if level['price']>hi: above.append(level)
      elif level['price']<lo: below.append(level)
      else:
        visible.append(level);yy=y(level['price'])
        parts.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{width-right}" y2="{yy:.1f}" stroke="{level["color"]}" stroke-width="2" stroke-dasharray="{level["dash"]}"/>')
    label_rows=sorted([(y(v['price']),v) for v in visible],key=lambda z:z[0]);label_positions=[]
    for actual_y,level in label_rows:
      label_y=actual_y-5
      if label_positions and label_y<label_positions[-1][0]+16: label_y=label_positions[-1][0]+16
      label_positions.append((label_y,actual_y,level))
    if label_positions:
      overflow=label_positions[-1][0]-(top+plot_h-4)
      if overflow>0: label_positions=[(a-overflow,b,c) for a,b,c in label_positions]
      underflow=(top+10)-label_positions[0][0]
      if underflow>0: label_positions=[(a+underflow,b,c) for a,b,c in label_positions]
    for label_y,actual_y,level in label_positions:
      parts.append(f'<line x1="{width-right-175}" y1="{actual_y:.1f}" x2="{width-right-5}" y2="{label_y+2:.1f}" stroke="{level["color"]}" stroke-width="1" opacity=".7"/>')
      parts.append(f'<text x="{width-right-5}" y="{label_y:.1f}" text-anchor="end" font-size="11" font-family="Arial" fill="{level["color"]}">{escape(level["label"])} {level["price"]:.2f}</text>')
    for direction,collection in [('up',above),('down',below)]:
      ordered=sorted(collection,key=lambda v:v['price'],reverse=(direction=='up'))
      for idx,level in enumerate(ordered):
        yy=top+13+idx*17 if direction=='up' else top+plot_h-13-idx*17
        arrow='&#9650;' if direction=='up' else '&#9660;'
        distance=abs(float(level['price'])-float(event.inversion_close))
        label=f'OFF-SCALE {arrow} {level["label"]} {level["price"]:.2f} | {distance:.2f} pts from IFVG close'
        parts.append(f'<text x="{width-right-5}" y="{yy:.1f}" text-anchor="end" font-size="11" font-family="Arial" font-weight="bold" fill="{level["color"]}">{label}</text>')
    sweep=pd.Timestamp(event.sweep_available_at).tz_convert('UTC');ifvg=pd.Timestamp(event.ifvg_available_at).tz_convert('UTC')
    times=pd.to_datetime(bars.timestamp_local,utc=True);si,ii=int(times.searchsorted(sweep)),int(times.searchsorted(ifvg))
    for idx,label,color in [(si,'Sweep available','#7c3aed'),(ii,'IFVG available','#2563eb')]:
      if 0<=idx<n:
        xx=left+(idx+.5)*step
        parts.append(f'<line x1="{xx:.1f}" y1="{top}" x2="{xx:.1f}" y2="{top+plot_h}" stroke="{color}" stroke-width="2" stroke-dasharray="5 4"/>')
        parts.append(f'<text x="{min(xx+5,width-right-120):.1f}" y="{top+18 if idx==si else top+38}" font-size="12" font-family="Arial" fill="{color}">{label}</text>')
    for i,row in enumerate(bars.itertuples()):
      x=left+(i+.5)*step;color='#16a34a' if row.close>=row.open else '#dc2626'
      parts.append(f'<line x1="{x:.1f}" y1="{y(row.high):.1f}" x2="{x:.1f}" y2="{y(row.low):.1f}" stroke="{color}" stroke-width="1.4"/>')
      yo,yc=y(row.open),y(row.close)
      parts.append(f'<rect x="{x-candle_w/2:.1f}" y="{min(yo,yc):.1f}" width="{candle_w:.1f}" height="{max(abs(yc-yo),1.2):.1f}" fill="{color}"/>')
    tick_step=max(1,n//10)
    for i in range(0,n,tick_step):
      x=left+(i+.5)*step;label=pd.Timestamp(bars.iloc[i].timestamp_local).strftime('%H:%M')
      parts.append(f'<text x="{x:.1f}" y="{height-58}" text-anchor="middle" font-size="11" font-family="Arial" fill="#444">{label}</text>')
    parts += [f'<text x="{width/2}" y="{height-20}" text-anchor="middle" font-size="13" font-family="Arial">New York time</text>',f'<text x="25" y="{height/2}" transform="rotate(-90 25 {height/2})" text-anchor="middle" font-size="13" font-family="Arial">MNQ price</text>','</svg>']
    return '\n'.join(parts)

def build_gallery(rows,events):
    by_id=events.set_index('event_id');cards=[]
    for row in rows:
      event=by_id.loc[row['event_id']];image_name=Path(row['chart_path']).name
      cards.append(f'<article><h2>{escape(row["event_id"])}</h2><p>Window: {escape(str(event.window))} | IFVG TF: {int(event.candidate_timeframe_minutes)}m | Sweep: {escape(str(event.sweep_available_at))} | IFVG: {escape(str(event.ifvg_available_at))}</p><img src="{escape(image_name)}" alt="B-2026 chart {escape(row["event_id"])}"><p><strong>Status:</strong> pending human adjudication. Geometric levels are research proxies, not verified official targets.</p></article>')
    head='<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fede B-2026 visual review v2</title><style>body{font-family:Arial,sans-serif;margin:24px;background:#f5f6f8;color:#18202b}header{max-width:1500px;margin:auto}main{display:grid;grid-template-columns:1fr;gap:24px;max-width:1500px;margin:24px auto}article{background:white;border:1px solid #d9dee7;border-radius:10px;padding:18px;overflow:hidden}h1{font-size:26px}h2{font-size:17px;overflow-wrap:anywhere}p{font-size:13px;color:#485465}img{width:100%;height:auto;border:1px solid #e3e7ed}@media(min-width:1100px){main{grid-template-columns:1fr 1fr}}</style></head><body><header><h1>Fede B-2026 - visual review v2</h1><p>Local zoom for sweep, IFVG and price response. Off-scale targets are shown at the chart edge. Discretionary labels remain blank.</p></header><main>'
    return head+''.join(cards)+'</main></body></html>'

def main():
    events=pd.read_csv(REPORTS/'fede_b2026_event_review_candidates_132.csv')
    index=pd.read_csv(REPORTS/'fede_b2026_priority_chart_index.csv')
    bars=pd.read_parquet(DERIVED/'MNQ_2026_window_bars.parquet').copy();bars['_utc']=pd.to_datetime(bars.timestamp_local,utc=True)
    alt=pd.read_csv(REPORTS/'fede_b2026_alternative_liquidity_targets_132.csv').set_index('event_id')
    micro=pd.read_csv(REPORTS/'fede_b2026_alternative_liquidity_targets_1x1_132.csv').set_index('event_id')
    OUT.mkdir(parents=True,exist_ok=True);rows=[]
    for _,idx in index.iterrows():
      found=events[events.event_id==idx.event_id]
      if len(found)!=1: raise ValueError(f'event lookup not unique: {idx.event_id}')
      event=found.iloc[0];t=pd.Timestamp(event.ifvg_available_at)
      if t.tzinfo is None: raise ValueError('naive IFVG timestamp')
      t=t.tz_convert('UTC')
      wb=bars[(bars.trading_date.astype(str)==str(event.trading_date))&(bars.window==event.window)&(bars._utc>=t-pd.Timedelta(minutes=15))&(bars._utc<=t+pd.Timedelta(minutes=20))].sort_values('_utc').copy()
      if wb.empty: raise ValueError(f'no chart bars for {idx.event_id}')
      a=alt.loc[idx.event_id] if idx.event_id in alt.index else None;m=micro.loc[idx.event_id] if idx.event_id in micro.index else None
      if a is not None and a.get('target_research_status')=='no_eligible_pre_event_target': a=None
      if m is not None and m.get('target_research_status')=='no_eligible_pre_event_target': m=None
      name=str(idx.event_id).replace('|','_').replace(':','-')+'.svg'
      (OUT/name).write_text(svg_chart(event,wb,a,m),encoding='utf-8')
      rows.append({'event_id':idx.event_id,'status':'created','chart_path':str((OUT/name).relative_to(ROOT)),'bar_count':int(len(wb)),'manual_review_required':True})
    pd.DataFrame(rows).to_csv(REPORTS/'fede_b2026_priority_chart_index_v2.csv',index=False)
    (OUT/'index.html').write_text(build_gallery(rows,events),encoding='utf-8')
    report={'status':'visual_review_package_v2_created_not_adjudicated','charts':len(rows),'improvements':['local zoom excludes distant targets from axis bounds','off-scale targets remain labeled with distance from IFVG close','nearby labels use collision-aware placement','HTML gallery generated'],'manual_labels_filled':0,'output':'reports/fede_b2026_chart_review_v2/index.html'}
    (REPORTS/'fede_b2026_chart_review_v2.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
