"""Section 491: visually inspected replay snapshots, not a source execution ledger."""
import json
from pathlib import Path
from decimal import Decimal
from fede_protected_swing_source_scope490 import OUT as PARENT
from fede_protected_swing_source_crosswalk476 import digest, QUEUE, EXPECTED
ROOT=Path(__file__).resolve().parent
D=ROOT/'reports/_source_video_temp/section491'
OUT=ROOT/'reports/fede_october_trailing_visual_section491_2026-12-13.json'
HASHES={
'download.log':'09a6cec3e3f301660f196ad27528faa44f81a6b1ec3fa51ab4996c0e848da018',
'f95Gt3-iIvo_trailing.mp4':'844d5c512a9f908bee6332c49aa0f0a9e0016b4b6707af154811ff6f38c3f972',
'frame_4.jpg':'1465ab057ae23266a323adb8f1dccec195ce27d68a0713ef831d0b44cb479fc0',
'frame_10.jpg':'3497dd3bba04b59b9d7ab607df1865c3e1488a849cb93cb787f720fc6c21d529',
'frame_16.jpg':'4c36a1ffe16de7973af63742beaf3e0900f10b6bb09bfeb0ae71e4105921a038',
'frame_22.jpg':'d72387963f154ac59d6ae065df0bc152e6e4d73d2376fcfa02ef6d5698b71ccd',
'frame_28.jpg':'9f79d59811aa7d3a9bb08ace506a414863e64791f10f8e897336a939b53b9f58',
'frame_34.jpg':'7b91b00b85ab907f64e596f4f7ea55bf38e06888c9bb4c3f9dec0de574d9eb75'}
def ticks(a,b):
    n=(Decimal(str(a))-Decimal(str(b)))*4
    if n!=n.to_integral_value():raise ValueError('Off-grid difference')
    return int(n)
def geometry(before,after):
    if before['quantity']<=0 or after['quantity']<=before['quantity']:raise ValueError('No displayed addition')
    if Decimal(after['stop'])<=Decimal(before['stop']):raise ValueError('No stop tightening')
    if before['target']!=after['target']:raise ValueError('Target differs')
    return dict(quantity_change=after['quantity']-before['quantity'],
        stop_move_ticks=ticks(after['stop'],before['stop']),
        average_move_ticks=ticks(after['average'],before['average']),
        risk_distance_ticks_from_rounded_labels=[ticks(x['average'],x['stop']) for x in (before,after)],
        reward_distance_ticks_from_rounded_labels=[ticks(x['target'],x['average']) for x in (before,after)],
        displayed_risk_ticks=[x['risk_label_ticks'] for x in (before,after)],
        displayed_reward_ticks=[x['reward_label_ticks'] for x in (before,after)],
        stop_still_below_displayed_average=Decimal(after['stop'])<Decimal(after['average']),
        displayed_tick_contract_product=[x['quantity']*x['risk_label_ticks'] for x in (before,after)],
        execution_reconciled=False)
def build():
    p=json.loads(PARENT.read_text(encoding='utf-8'))
    if p['section']!=490 or p['summary']['case_adjudications']!=0:raise ValueError('Parent changed')
    if digest(QUEUE)!=EXPECTED['queue']:raise ValueError('Manual queue changed')
    for f,h in HASHES.items():
        if digest(D/f)!=h:raise ValueError(f'Local evidence changed: {f}')
    log=(D/'download.log').read_bytes()
    if b'1574.0-1610.0' not in log or b'f95Gt3-iIvo' not in log:raise ValueError('Clip provenance missing')
    before=dict(quantity=30,average='31139.00',stop='31074.00',target='31224.50',risk_label_ticks=260,reward_label_ticks=342)
    after=dict(quantity=40,average='31141.00',stop='31094.50',target='31224.50',risk_label_ticks=186,reward_label_ticks=335)
    snapshots=[]
    for t in (4,10,16,22,28,34):
        snapshots.append(dict(relative_offset_seconds=t,sha256=HASHES[f'frame_{t}.jpg'],
            state='before' if t<22 else 'after',
            marked_upper_horizontal_line_above_visible_latest_candle=True,
            visible_support_rectangle=True,replay_interface=True,
            visible_buy10_notification=t==22,visible_quantity_menu=t==16,
            displayed_chart_date='2026-10-02' if t==10 else None))
    return dict(section=491,parent_sha256=digest(PARENT),queue_sha256=digest(QUEUE),
        video_id='f95Gt3-iIvo',publication_date='2026-10-28',
        clip_requested_seconds=[1574,1610],clip_sha256=HASHES['f95Gt3-iIvo_trailing.mp4'],
        acquisition_log_sha256=HASHES['download.log'],relative_offsets_not_authenticated_source_clock=True,
        chart=dict(symbol='MNQZ2026',timeframe_minutes=1,displayed_date='2026-10-02',timezone_verified=False,
            environment='TradingView replay'),
        snapshots=snapshots,displayed_before=before,displayed_after=after,geometry=geometry(before,after),
        source_structure_point=None,source_protected_low=None,source_stop_buffer=None,source_trailing_selector=None,
        findings=['Six original local frame images inspected; support rectangle and upper black horizontal mark visible.',
            'Displayed quantity increases from 30 to 40 between relative frames 16 and 22; frame 22 shows replay buy-10 notification.',
            'Stop label moves upward while target unchanged; remains below displayed average.',
            'Latest visible candles remain below the marked upper line in sampled frames, including after change; cannot bind that line to narrated break condition.',
            'Displayed target distance after change is 335 ticks versus 334 from rounded price labels; do not infer exact weighted fill or correct replay display.'],
        limitations=['Video-only clip; no independent audio review. Requested source span is not authenticated frame alignment.',
            'Sampled frames do not establish uninterrupted intrabar sequence or identity of structural reference, support zone or selected protected low.',
            'Publication date differs from visible replay chart date; no source trade/fill or timezone authentication.',
            'UI values are replay observations, not actual risk accounting or position recommendations. Original management engine and six-case queue unchanged.'],
        summary=dict(frames_reviewed=6,source_structure_points_selected=0,source_case_adjudications=0),
        trade_signals=0,live_orders=0,backtest_trades=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r['geometry']),flush=True)
