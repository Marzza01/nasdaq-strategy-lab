"""Section 490: source-scoped protected swing creation versus trailing."""
from pathlib import Path
import json
from fede_protected_swing_source_crosswalk476 import norm,digest
from fede_ifvg_version_scope import cues,window
from fede_protected_swing_closure489 import OUT as PARENT, QUEUE, EXPECTED
ROOT=Path(__file__).resolve().parent
R=ROOT/'reports'
D=R/'_source_caption_temp'
OUT=R/'fede_protected_swing_source_scope_section490_2026-12-13.json'
TRACKS={
 'june_2025':('b3J2WrpJVa8.es-orig.vtt','223ef9ab5e165dc8ea017a3d738c8581b3a4c5f08c30108fd6d05731525993eb','b3J2WrpJVa8'),
 'live_2025':('QurhLU2tpns.es-orig.vtt','cb0e281a28ace7c26cda1cc933c32ab5c4984859cc76811bf89a4d8300a59750','QurhLU2tpns'),
 'october_2026':('section409/f95Gt3-iIvo.es-orig.vtt','01e1286eca07f7b53c737837e0cd682ca62b06795ad68cca7bde55eb86c14a2c','f95Gt3-iIvo')}
# Phrases only serve to re-identify the inspected ASR evidence, not a transcript.
SPANS=[
 ('june_2025',1350,1395,('no tiene ningun low protegido','minimos que no fueron balanceados','metodo rebalance'),
  'rebalance_context','In this example the absence of a protected low motivates seeking unbalanced lows or untested zones; no automatic entry.'),
 ('june_2025',1710,1765,('previous week high','se genera una nueva pierna','maximo pasa a estar protegido','liquidamos un maximo','rebalance'),
  'rebalance_protected_high','Separate historical short example: prior-week-high sweep, new leg, one gap and IFVG; first nearby rebalance point is a 5m FVG.'),
 ('live_2025',920,973,('no tenes este minimo protegido','toma de liquidez','favor de la estructura','estar protegido'),
  'protected_low_context','Contrast between an unprotected low that can be swept again and a liquidity take aligned with structure.'),
 ('october_2026',998,1044,('nuevo minimo','minimos de reaccion','vela que rompe'),
  'trailing_reaction_context','Discussion of anchoring a stop to a new reaction low and observing a breaking candle in a long management example.'),
 ('october_2026',1045,1070,('quiebre estructura','cierre por encima','abajo de este low'),
  'trailing_close_example','Explicit wait for a structure break and close above an area before example addition or possible stop adjustment; alternatives are discussed.'),
 ('october_2026',1080,1135,('entrada siempre se va a ir promediando','no tiene tanto sentido','minimo protegido','nuevo minimo'),
  'break_even_context','Averaging changes the entry; automatic break-even may remove a position while its narrative remains valid. New FVG and low discussed for optional stop change.'),
 ('october_2026',1300,1355,('tendencia clara','low protegido','ningun obstaculo hacia nuestro tp','riesgo variable'),
  'variable_risk_context','Protected low appears with trend, manipulation, IFVG, clear DOL and unobstructed target path as quality context for variable risk.'),
 ('october_2026',1560,1620,('order block','para trackar el stop loss tiene que haber un quiebre de','estructura de este punto','nuevo low protegido','mover el stop loss'),
  'trailing_structure_requirement','In this later long management example Fede explicitly requires a break of the referenced structure before trailing, after discussing respected FVG/OB. Then the new protected low is discussed.')]
def anchor_rows(tracks):
    rows=[]
    for key,a,b,terms,role,meaning in SPANS:
        track=tracks[key]
        text=norm(window(track,a,b))
        if not all(norm(term) in text for term in terms):raise ValueError(f'Caption anchor missing: {key} {a}-{b}')
        rows.append(dict(source=key,span_seconds=[a,b],role=role,source_observation=meaning,caption_terms_verified=len(terms),
            independent_audio_review=False,exact_chart_reference_confirmed=False))
    return rows
def build():
    parent=json.loads(PARENT.read_text(encoding='utf-8'))
    if parent['section']!=489 or parent['summary']['source_adjudications']!=0:raise ValueError('Parent changed')
    if digest(QUEUE)!=EXPECTED['queue']:raise ValueError('Manual queue changed')
    tracks={}
    for key,(file,sha,video) in TRACKS.items():
        p=D/file
        if digest(p)!=sha:raise ValueError('Caption identity changed')
        tracks[key]=cues(p.read_bytes())
    rows=anchor_rows(tracks)
    return dict(section=490,parent_sha256=digest(PARENT),queue_sha256=digest(QUEUE),
        sources={k:dict(video_id=v[2],caption_sha256=v[1],track='Spanish automatic captions') for k,v in TRACKS.items()},
        passages=rows,source_distinctions={
            'initial_protected_swing':'Historical June rebalance and July live examples corroborate sweep/structure context, not an exact swing selector.',
            'subsequent_protected_low':'October 28 example explicitly requires structure break before trailing; not a universal initial entry condition.',
            'break_even':'October averaging context differs from historical discretionary break-even; no automatic rule imported.',
            'risk':'October protected low is one quality factor, not sufficient to calculate size.',
            'smt_expiry':'No new exact expiry or protected swing invalidation condition established.'},
        unresolved=['Exact structure point, pivot selection and stop buffer','Independent chart/audio verification of October 1560-1620 passage','Generalization to other direction/models/dates','Native feed and case-level source identity'],
        summary=dict(sources=len(TRACKS),passages=len(rows),later_profile_passages=sum(x['source']=='october_2026' for x in rows),
            case_adjudications=0,new_universal_rules=0),
        source_protected_swing_selector=None,source_trailing_selector=None,source_stop_buffer=None,
        limitations=['Reopened exact archived ASR tracks; no independent audio or fresh visual adjudication.',
            'June rebalance and July live examples are historical. October 28 management passage is version-scoped, not the definitive August M1/M2/M3 entry policy.',
            'No case-level decisions, no performance evaluation, no source rule promotion.'],
        trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    if OUT.exists():raise FileExistsError(OUT)
    OUT.write_bytes((json.dumps(r,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(r['summary']),flush=True)
