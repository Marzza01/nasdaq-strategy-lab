"""Section 510: bounded screen-scale comparator for the selected August M2 gap."""
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
import json
from fede_2026_m2_replay_step import build as replay_build,PUBLIC,FRAME_HASHES
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'reports/fede_m2_screen_scale_section510_2026-12-13.json'
# Fresh visual reinspection of cached 1920x1080 frames 1069,1070,1071.5,1072.
# Coordinates are approximate manual readings, not an authenticated price axis.
SCREEN=dict(upper=532,lower=544,first_close=519,first_low=551,
            entry=551,stop=440,target=838,next_close=547)
LABELS=dict(stop_ticks=156,target_ticks=400)

def scale(s,tolerance):
    if type(tolerance) is not int or tolerance<0:raise ValueError('Invalid pixel uncertainty')
    intervals=[]
    for distance,count in [(s['entry']-s['stop'],LABELS['stop_ticks']),
                           (s['target']-s['entry'],LABELS['target_ticks'])]:
        if distance<=2*tolerance:raise ValueError('Unresolved scale')
        intervals.append((F(distance-2*tolerance,count),F(distance+2*tolerance,count)))
    lo=max(x[0] for x in intervals);hi=min(x[1] for x in intervals)
    if lo>hi:raise ValueError('Scale labels inconsistent')
    return lo,hi

def interval(d,t,sc):
    # Signed intervals; all four extreme combinations, conservative independent errors.
    values=[F(x)/k for x in (d-2*t,d+2*t) for k in sc]
    return min(values),max(values)

def compare(local,t):
    sc=scale(SCREEN,t)
    diffs=dict(gap_width_ticks=SCREEN['lower']-SCREEN['upper'],
               first_wick_below_edge_ticks=SCREEN['first_low']-SCREEN['lower'],
               first_close_above_edge_ticks=SCREEN['lower']-SCREEN['first_close'],
               next_close_below_edge_ticks=SCREEN['next_close']-SCREEN['lower'])
    bounds={k:interval(v,t,sc) for k,v in diffs.items()}
    return dict(tolerance_each_px=t,scale_px_per_tick=[str(x) for x in sc],
        dimensions=[dict(metric=k,pixel_difference=diffs[k],tick_interval_exact=[str(x) for x in b],
                         tick_interval_approx=[round(float(x),3) for x in b],
                         archive_comparisons={sym:dict(ticks=r[k],inside=b[0]<=r[k]<=b[1]) for sym,r in local.items()})
                    for k,b in bounds.items()])

def build():
    parent=json.loads(PUBLIC.read_text(encoding='utf-8'))
    if replay_build()!=parent or IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026:raise ValueError('Parent replay mismatch')
    frames=['1069','1070','1071.5','1072']
    # Reuse existing recorded dimensions; target edge newly inspected at 1070.
    return dict(section=510,parent_sha256=sha256(PUBLIC.read_bytes()).hexdigest(),
        reinspected_frame_hashes={k:FRAME_HASHES[k] for k in frames},screen_px=SCREEN,displayed_ticks=LABELS,
        comparisons=[compare(parent['local_comparators'],t) for t in (2,3,4)],
        sample_order=dict(drawing_visible_before_next_candle=True,drawn_entry_at_first_wick_level_approx=True,
                          source_first_accepted_trigger=None,source_first_rejected_trigger=None),
        limitations=['Approximate manual screen readings; assumed linear and unchanged scale, no authenticated price axis.',
          'Two label distances share an entry anchor; interval intersection is a conservative compatibility check, not independent statistical evidence.',
          'NQ and MNQ archives are correlated and not the authenticated chart feed. Compatibility does not identify either.',
          'Pixel uncertainty is an analyst-selected sensitivity, not a source buffer. Drawing is not an execution or a confirmed acceptance rule.'],
        source_model_certified=False,source_feed_authenticated=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
    for c in r['comparisons']:
        print(c['tolerance_each_px'],[(d['metric'],d['tick_interval_approx'],{s:r['inside'] for s,r in d['archive_comparisons'].items()}) for d in c['dimensions']],flush=True)
