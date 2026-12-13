"""Section 509: model-specific source obligations vs conservative review fields.
No automatic condition assignment, source selector, or new trading rule.
"""
from pathlib import Path
from hashlib import sha256
import json,re,unicodedata
from collections import Counter
from fede_ifvg_version_scope import cues,window
from fede_2026_model_review_contract import SHARED,SPECIFIC
ROOT=Path(__file__).resolve().parent
CAP=ROOT/'reports/_source_caption_temp/IzV6U0RjU7k.es.vtt'
ASR=ROOT/'FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md'
CAP_SHA='d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e'
ASR_SHA='90d74398d93b65da2962a99a784b919ad08c3830fa085d9c5305ed59ef47fa50'
OUT=ROOT/'reports/fede_august_m2_m3_source_framework_section509_2026-12-13.json'
def norm(s):
    return ' '.join(''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c)).split())
# Paired automatic transcripts, not independent human audio verification.
ANCHORS={
 'm2_opening':(640,680,'00:11:01',('8:00','no manipulo','continuacion'),('no manipulo','continuacion')),
 'm2_sequence':(680,715,'00:11:17',('retroceso y una continuacion','apertura','expansion'),('retroceso y una continuacion','expansion')),
 'm2_flow':(680,715,'00:11:32',('sumarnos a la corriente','modelo de continuacion'),('sumarnos a la corriente','modelo de continuacion')),
 'm3_opening':(705,740,'00:11:51',('expansion','no nos dio una buena continuacion','retroceso'),('expansion','no nos dio una buena continuacion','retroceso')),
 'fallback':(750,790,'00:12:39',('posibilidad de entrada','tomaremos un retroceso'),('posibilidad de entrada','tomaremos un retroceso')),
 'cooccurrence':(790,823,'00:13:12',('se dieron las dos','se perdieron un trade','otra posibilidad'),('se dieron las dos','se perdieron un trade','otra posibilidad')),
 'm3_destination':(900,940,'00:14:48',('puntos de interes que el mercado todavia','no alcanzo'),('puntos de interes que el mercado todavia','no alcanzo')),
 'm3_context':(930,950,'00:15:28',('mas bajista que alcista','liquido un minimo','punto de interes'),('mas bajista que alcista','liquido un minimo','punto de interes')),
 'm2_management':(1070,1115,'00:17:51',('muchas de las veces','primer minimo','primer maximo'),('muchas de las veces','primer minimo','primer maximo'))
}
def evidence():
    raw=CAP.read_bytes();asr=ASR.read_bytes()
    if sha256(raw).hexdigest()!=CAP_SHA or sha256(asr).hexdigest()!=ASR_SHA:raise ValueError('Source identity changed')
    c=cues(raw);txt=asr.decode('utf-8-sig')
    out={}
    for k,(a,b,t,ct,dt) in ANCHORS.items():
        paragraphs=[x for x in txt.splitlines() if x.startswith('['+t+']')]
        if len(paragraphs)!=1 or not all(norm(x) in norm(paragraphs[0]) for x in dt) or not all(norm(x) in norm(window(c,a,b)) for x in ct):
            raise ValueError('Source anchor missing: '+k)
        out[k]=dict(caption_seconds=[a,b],descript_paragraph=t)
    # Additional original-caption anchors; explicitly single ASR track in this pass.
    for k,a,b,terms in [
        ('shared_concepts',594,613,('toma de liquidez','ifvg','objetivo claro')),
        ('m3_geometry',860,900,('toma de liquidez','reaccionando a un fair value gap','invalidarlo')),
        ('m2_example',1045,1080,('fair value gap de 5 minutos','ifvg de un minuto','nico fair value gap')),
        ('m2_objective',1000,1045,('no tuvimos un muy','marcar un objetivo')),
        ('htf_context',810,839,('temporalidades grandes','1 hora','4 horas','15 minutos')),
        ('stop_after_trade',1115,1145,('variable dos','tp me voy','stop loss me voy'))]:
        if not all(norm(x) in norm(window(c,a,b)) for x in terms):raise ValueError('Source anchor missing: '+k)
        out[k]=dict(caption_seconds=[a,b],descript_paragraph=None)
    return out
# A requirement is a question for adjudication, not a ready-made answer.
SPECS={
 'M2':{
 'liquidity_selection':('shared_concept_context_unresolved',['shared_concepts','m2_opening'],'Identify the actual liquidity reference, timing and relevance; explicitly distinguish pre-open manipulation, opening manipulation and no opening manipulation.','Do not require the M1 opening sweep or infer that every form of liquidity review is optional.'),
 'poi_reaction':('worked_example',['m2_example'],'Identify selected POI, formation cadence, bounds, contact and directional reaction.','5m FVG in this example does not establish universal cadence or reaction threshold.'),
 'ifvg_invalidation':('shared_concept_worked_example',['shared_concepts','m2_example'],'Bind selected opposing gap, first wick and close, evidence of first accepted confirmation.','1m example is not proof of mandatory close, expiry or reuse.'),
 'target_selection':('shared_concept_worked_example',['shared_concepts','m2_objective','m2_management'],'Adjudicate final target separately from intermediate non-target swing and known-at clock.','Do not choose by later result or set automatic BE on contact.'),
 'path_clarity':('worked_example',['m2_example'],'Identify endpoints, cadence and gap eligibility for the narrated single-gap path.','A universal count of exactly one active gap is unconfirmed.'),
 'htf_context_reviewed':('context_preference',['htf_context','m2_flow'],'Record HTF evidence, timeframes and relation to trade direction.','No universal hierarchy or hard direction veto.'),
 'expansion':('explicit_model_sequence',['m2_sequence'],'Identify opening reference and expansion endpoint; distinguish pre-open context.','No fixed minimum displacement or swing width.'),
 'pullback':('explicit_model_sequence',['m2_sequence','m2_example'],'Identify retracement after expansion and selected POI interaction.','No fixed percentage or automatic contact-to-reaction conversion.'),
 'continuation':('explicit_model_sequence',['m2_flow','m2_example'],'Adjudicate continuation in expansion direction and actual accepted trigger.','No automatic model eligibility from geometry or time alone.')
 },
 'M3':{
 'liquidity_selection':('shared_concept_worked_example',['shared_concepts','m3_geometry','m3_context'],'Identify swept reference, threshold, timeframe and recovery.','Illustrated low sweep does not establish universal wick/close sequence.'),
 'poi_reaction':('shared_concept_worked_example',['m3_geometry','m3_context'],'Identify reaction zone and distinguish it from destination POI.','No universal fixed cadence, boundary or mitigation selector.'),
 'ifvg_invalidation':('shared_concept_worked_example',['shared_concepts','m3_geometry'],'Bind actual 30s gap and first accepted confirmation to native data.','30s example route; first wick vs body close remains open.'),
 'target_selection':('explicit_model_objective',['m3_destination'],'Select an unreached destination POI distinct from reaction area; adjudicate exact target/offset.','No fixed nearest-zone or full-fill rule.'),
 'path_clarity':('engineering_field_source_scope_open',['m3_geometry'],'Record path, active opposing zones and their roles; obtain a source-specific clarity criterion.','Do not import M2 single-gap count as mandatory M3 condition.'),
 'htf_context_reviewed':('context_preference_with_countertrend_example',['htf_context','m3_context'],'Record HTF context and direction relation; explain retracement role and evidence.','Do not equate HTF review with mandatory trend alignment or universal countertrend permission.'),
 'retracement':('explicit_model_sequence',['m3_opening','fallback','cooccurrence'],'Adjudicate initial expansion, missing suitable earlier entries, retracement and separate execution status.','Earlier missed opportunity is not proven equivalent to no_entry; exact fallback eligibility open.')
 }}
def build():
    anchors=evidence();rows=[]
    for model,specs in SPECS.items():
        if set(specs)!=set(SHARED+SPECIFIC[model]):raise ValueError('Contract field inventory changed')
        for field in SHARED+SPECIFIC[model]:
            role,refs,task,boundary=specs[field]
            if not set(refs)<=anchors.keys():raise ValueError('Unbound evidence')
            rows.append(dict(model=model,field=field,source_role=role,anchor_ids=refs,
                adjudication_required=task,prohibited_inference=boundary,case_state=None,
                source_selector_certified=False))
    return dict(section=509,source_video_id='IzV6U0RjU7k',source_hashes=dict(caption=CAP_SHA,descript=ASR_SHA),
        anchors=anchors,fields=rows,summary=dict(fields=len(rows),m2_fields=9,m3_fields=7,paired_anchors=len(ANCHORS),
            caption_only_anchors=len(anchors)-len(ANCHORS),roles=dict(Counter(r['source_role'] for r in rows))),
        source_boundaries=dict(m2_opening_manipulation_required=False,m2_any_liquidity_review_optional_certified=False,
          m3_universal_htf_alignment_certified=False,m3_universal_countertrend_permission_certified=False,
          m3_single_gap_mandatory_certified=False,missed_equals_no_entry_certified=False,
          new_trade_after_taken_certified=False),
        limitations=['Both transcripts are automatic and of the same video. Prior visual reviews distinguish chart examples from rules; no fresh frame or human audio review here.',
          'Narrated role mapping and adjudication questions only. Exact selectors, source-specific mandatory conditions and case states remain unresolved.',
          'Existing manual contract and dossiers unchanged; no native August acquisition or independent holdout.'],
        source_model_certified=False,execution_authorized=False,trade_signals=0,backtest_trades=0,live_orders=0)
if __name__=='__main__':
    r=build()
    with OUT.open('x',encoding='utf-8',newline='\n') as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
    print(r['summary'],flush=True)
