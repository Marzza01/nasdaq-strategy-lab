from __future__ import annotations
import hashlib, html, json, re, unicodedata
from pathlib import Path
from typing import Any

ROOT=Path(__file__).resolve().parent
TRANSCRIPT=ROOT/"FEDE_DEFINITIVE_2026_DESCRIPT_TRANSCRIPT_2026-12-05.md"
CAPTIONS=ROOT/"reports"/"_source_caption_temp"/"IzV6U0RjU7k.es.vtt"
PRIMARY=ROOT/"reports"/"fede_definitive_2026_primary_visual_evidence_2026-12-05"/"manifest.json"
M3=ROOT/"reports"/"fede_definitive_2026_model3_context_sequence_2026-12-05"/"manifest.json"
M2=ROOT/"reports"/"fede_definitive_2026_model2_poi_visual_evidence_2026-12-05"/"manifest.json"
OUT_JSON=ROOT/"reports"/"fede_f01_07_scenario_precedence_refinement_2026-12-05.json"
OUT_MD=ROOT/"FEDE_F01_07_SCENARIO_PRECEDENCE_REFINEMENT_2026-12-05.md"

def sha256(p:Path)->str:
 h=hashlib.sha256()
 with p.open("rb") as f:
  for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
 return h.hexdigest()

def norm(s:str)->str:
 s=unicodedata.normalize("NFKD",s.casefold())
 s="".join(c for c in s if not unicodedata.combining(c))
 return " ".join(re.sub(r"[^a-z0-9]+"," ",s).split())

def build_audit()->dict[str,Any]:
 for p in (TRANSCRIPT,CAPTIONS,PRIMARY,M3,M2):
  if not p.exists(): raise FileNotFoundError(p)
 tr=norm(TRANSCRIPT.read_text(encoding="utf-8"))
 cap=norm(html.unescape(re.sub(r"<[^>]+>","",CAPTIONS.read_text(encoding="utf-8"))))
 tr_checks={
  "cooccurrence":"se dieron las dos",
  "missed_trade":"tuvieron la chance de tomar la otra posibilidad",
  "m1_and_m3_first_fragment":"tercera variable que se dio aca",
  "m1_and_m3_second_fragment":"tambien tuvimos la primera variable",
  "one_trade_guard":"si ya tomamos una variable",
  "tp_sl_exit":"con un tp me voy del mercado y con un stop loss me voy del mercado",
  "trend_direction":"a favor de la tendencia",
  "bearish_global_context":"mas bajista que alcista",
  "htf_1h_4h_15m":"tendencia de una hora de cuatro horas de quince minutos",
 }
 for k,v in tr_checks.items():
  if norm(v) not in tr: raise AssertionError(f"Descript ASR missing {k}")
 cap_checks={
  "cooccurrence":"se dieron las dos",
  "m1_and_m3_first_fragment":"tercera variable que se dio aca",
  "m1_and_m3_second_fragment":"tambien tuvimos la primera variable",
  "m2_5m_fvg":"fair value gap de 5 minutos",
  "m2_1m_ifvg":"ifvg de un minuto",
  "m2_unique_gap":"un unico fair value gap en el camino",
  "trend_direction":"a favor de la tendencia",
 }
 for k,v in cap_checks.items():
  if norm(v) not in cap: raise AssertionError(f"YouTube captions missing {k}")
 primary=json.loads(PRIMARY.read_text(encoding="utf-8"))
 m3=primary["visual_adjudication"]["model3_1520_1525"]
 if (m3.get("timeframe"),m3.get("direction"),m3.get("date"))!=("30s","long","2026-08-20"):
  raise AssertionError("20-Aug M3 4K visual adjudication changed")
 m3_manifest=json.loads(M3.read_text(encoding="utf-8"))
 m2_manifest=json.loads(M2.read_text(encoding="utf-8"))
 if m3_manifest.get("frame_count")!=9 or m2_manifest.get("frame_count")!=11:
  raise AssertionError("Unexpected 4K Model 2/3 evidence manifest")

 spans=[
  {"start":"09:32","end":"10:43","topic":"M1 / apertura","finding":"M1 se presenta como la variable preferida: apertura, toma/manipulacion de liquidez, reaccion a POI/FVG, IFVG y objetivo claro; el ejemplo temprano se ubica aproximadamente entre 09:30 y 10:00 ET.","evidence":"Descript ASR + subtitulos automaticos + diagramas 4K","scope":"Regla y ejemplo 2026; ventana horaria orientativa."},
  {"start":"10:43","end":"11:40","topic":"M2 / expansion y continuacion","finding":"Si M1 no ofrece una entrada temprana, puede haber manipulacion anterior (por ejemplo 08:00-08:15) o ninguna; si hay expansion, se espera retroceso y continuacion. El ejemplo POI es FVG 5m y entrada IFVG 1m.","evidence":"Descript ASR + subtitulos automaticos + 4K Model 2","scope":"La pareja 5m/1m es un ejemplo, no una exigencia universal."},
  {"start":"11:42","end":"12:39","topic":"M3 / retroceso","finding":"Si la expansion no produce una buena entrada de continuacion, se busca el retroceso. El orador resume las variables como toma de liquidez e IFVG; si las condiciones generales son malas, no opera.","evidence":"Descript ASR + subtitulos automaticos + 4K Model 3","scope":"Fallback de escenario, no senal automatica."},
  {"start":"13:20","end":"13:27","topic":"Coocurrencia","finding":"El orador dice que en el ejemplo del dia anterior se dieron dos variables y que, si se perdia una operacion, quedaba la posibilidad de tomar la otra.","evidence":"Descript ASR + subtitulos automaticos","scope":"Coocurrencia verbal en una jornada; no prueba simultaneidad de entradas ni habilita varias operaciones."},
  {"start":"13:28","end":"13:53","topic":"Contexto HTF","finding":"El analisis empieza en temporalidades grandes; si la ejecucion es en 1m, se debe entender la tendencia/contexto de 1H, 4H y 15m.","evidence":"Descript ASR + subtitulos automaticos","scope":"La frase condiciona el ejemplo a una entrada en 1m; no convierte 1m en temporalidad universal."},
  {"start":"14:04","end":"15:42","topic":"Mecanica M3","finding":"El ejemplo describe un minimo alcanzado sin cierre por debajo, recuperacion por encima de un maximo relevante, reaccion a FVG/POI, invalidacion del FVG como IFVG de entrada y objetivo en FVGs aun no alcanzados.","evidence":"Descript ASR + subtitulos automaticos + secuencia visual 4K","scope":"No establece selector universal de swing/POI ni criterio cuerpo/mecha definitivo para 2026."},
  {"start":"15:20","end":"15:42","topic":"Ejemplo M3 contradirreccional","finding":"El ejemplo visual 4K del 20-ago-2026 es un long en 30s; el audio describe la direccion global como mas bajista que alcista.","evidence":"Audio/ASR + manifest visual 4K","scope":"Un ejemplo de retroceso contradirreccional; no permiso general contra tendencia."},
  {"start":"16:04","end":"16:21","topic":"M3 y M1 en la misma jornada","finding":"El orador identifica que se dio la tercera variable y tambien la primera; describe M1 como una venta a favor de la tendencia bajista.","evidence":"Descript ASR + subtitulos automaticos","scope":"Evidencia verbal; no hay frame 4K especifico de 16:04-16:21 en el paquete revisado para medir niveles/POI."},
  {"start":"17:18","end":"17:45","topic":"Ejemplo POI de M2","finding":"El ejemplo identifica FVG 5m como POI; el precio entra y aparece IFVG 1m para venta. Se menciona un unico FVG en el camino al objetivo.","evidence":"Subtitulos automaticos + 4K Model 2","scope":"Ejemplo concreto, no regla universal de timeframe o ranking de FVG."},
  {"start":"18:30","end":"18:45","topic":"Limite de ejecucion","finding":"Si ya se tomo una variable al inicio, no se busca otra; con TP o stop loss se abandona el mercado.","evidence":"Descript ASR + subtitulos automaticos","scope":"Limite de ejecucion; coocurrencia no significa apilar operaciones."},
  {"start":"19:29","end":"19:30","topic":"Direccion M1/M2","finding":"El orador dice que lo ideal es que M1 y M2 vayan a favor de la tendencia.","evidence":"Descript ASR + subtitulos automaticos","scope":"Se conserva como ideal/preferencia, no como veto matematico universal."},
  {"start":"20:05","end":"20:30","topic":"Plan y sesiones","finding":"El plan indica 0.5%-0.7% de riesgo por operacion, un trade al dia, un TP o stop y salir; si se operan ambas sesiones, un trade por sesion.","evidence":"Descript ASR + subtitulos automaticos + slide 4K","scope":"Se conserva la redaccion del plan; no se reinterpreta como permiso para reentradas."},
 ]
 return {
  "audit":"fede_f01_07_scenario_precedence_and_cooccurrence_refinement",
  "date":"2026-12-05","task":"F01-07","status":"partial",
  "primary_source":{"video_id":"IzV6U0RjU7k","title":"Estrategia definitiva 2026","published":"2026-08-27","url":"https://www.youtube.com/watch?v=IzV6U0RjU7k","duration_seconds":1345.94,"original_audio_sha256":"4c02826aa915be095525a92e262006aabaae0ef5601aeac304e5b62ec0981d74","original_4k_video_sha256":"b16fefc9f525226a69a704919d6a0597c549a195d334bcba02d2abe866ca02f3","transcript_quality":"Descript ASR and YouTube captions are automatic; neither is human-verified."},
  "source_assets":[
   {"path":str(TRANSCRIPT.relative_to(ROOT)),"kind":"Descript automatic transcript","bytes":TRANSCRIPT.stat().st_size,"sha256":sha256(TRANSCRIPT)},
   {"path":str(CAPTIONS.relative_to(ROOT)),"kind":"YouTube Spanish automatic captions","bytes":CAPTIONS.stat().st_size,"sha256":sha256(CAPTIONS)},
   {"path":str(PRIMARY.relative_to(ROOT)),"kind":"4K primary visual evidence manifest","bytes":PRIMARY.stat().st_size,"sha256":sha256(PRIMARY)},
   {"path":str(M3.relative_to(ROOT)),"kind":"4K Model 3 visual evidence manifest","bytes":M3.stat().st_size,"sha256":sha256(M3)},
   {"path":str(M2.relative_to(ROOT)),"kind":"4K Model 2 visual evidence manifest","bytes":M2.stat().st_size,"sha256":sha256(M2)}
  ],
  "scenario_precedence":{
   "evaluation_order":["M1","M2","M3"],
   "interpretation":"Fallback/evaluation order, not strict exclusivity of which scenarios may occur during one day.",
   "same_day_cooccurrence_supported":True,
   "cooccurrence_evidence":["13:20-13:27","16:04-16:21"],
   "missed_opportunity_note":"If one opportunity is missed, another variable may still appear later in the same day.",
   "execution_guard":"Once a variable has been traded, do not continue searching for another; after TP or SL, leave the market.",
   "session_plan_verbatim":"One trade per day; if both sessions are traded, one trade per session.",
   "poor_conditions":"If overall conditions are poor, do not trade."
  },
  "model_direction_and_timeframes":{
   "m1_m2_trend_alignment":"The speaker says it is ideal for M1 and M2 trades to be in the trend direction; this is an ideal/preference, not a universal hard veto.",
   "m3_character":"Retracement fallback after expansion without a valid continuation entry.",
   "m3_counter_directional_example":{"date":m3["date"],"timeframe":m3["timeframe"],"direction":m3["direction"],"global_context":m3["global_context_spoken"],"closed_pnl_points":m3["closed_pnl_points"],"visual_risk_reward_sequence":m3["visual_risk_reward_sequence"],"interpretation":"One counter-directional retracement illustration; no general countertrend permission or Daily Bias override is established."},
   "htf_context":"The 1H/4H/15m statement is explicitly phrased for a 1m entry. The worked M3 example is shown on 30s; do not hardcode 1m as the universal execution timeframe.",
   "m2_poi_example":{"poi_timeframe":"5m","poi":"FVG","entry_timeframe":"1m","entry_reference":"IFVG sell","unique_fvg_on_path_to_target":True,"interpretation":"Specific worked example, not a universal timeframe or FVG-ranking rule."}
  },
  "source_spans":spans,
  "transcription_discrepancies":[
   {"time":"10:02","descript_asr":"IFBG","youtube_caption":"IFVG","treatment":"Use IFVG as the working term after cross-check; both transcripts remain automatic."},
   {"time":"17:18-17:30","descript_asr":"A phrase rendered as 4H de cinco minutos","youtube_caption_and_4k_visual":"5-minute FVG POI","treatment":"Use 5m FVG for this example because caption and 4K chart timeframe agree; do not use the isolated ASR rendering."}
  ],
  "methodology_boundary":[
   "Scenario co-occurrence is supported by source narration, but the 16:04-16:21 M1 example is not separately adjudicated at chart/price level in the extracted 4K frame set.",
   "The 1H/4H/15m context gate is spoken in the context of a 1m entry; the worked M3 example is 30s.",
   "The M1/M2 trend statement is expressed as lo ideal; do not strengthen it into a hard mathematical condition.",
   "The 20-Aug M3 counter-directional long is one example only; general M3 eligibility and relationship to Daily Bias remain unresolved.",
   "No human-verified transcript, exact 1H/4H replay, exact POI prices, general FVG ranking, 2026 wick-vs-body IFVG rule, or source-matched replay of the six local events is supplied by this refinement.",
   "F01-07 remains partial; no automatic scenario detector, signal, backtest trade or live order is authorized."
  ],
  "summary":{"scenario_order":"M1 -> M2 -> M3","strict_mutual_exclusivity":False,"same_day_cooccurrence":True,"one_trade_guard_preserved":True,"m1_m2_trend_ideal_preserved":True,"m3_general_countertrend_rule":False,"m3_30s_example_verified":True,"m2_5m_fvg_to_1m_ifvg_example_verified":True,"manual_adjudications_created":0,"trade_signals":0,"backtest_trades":0,"live_orders":0}
 }

def render_markdown(d):
 lines=[
 "# Fede F01-07 - refinamiento de precedencia y coocurrencia de M1/M2/M3","",
 "Fecha: 2026-12-05","",
 "## Resultado principal","",
 "La secuencia M1 -> M2 -> M3 es un orden de evaluacion/fallback, pero no significa que solo pueda aparecer un modelo en una jornada. En 13:20-13:27 el orador dice que en el ejemplo se dieron dos variables y que, si se perdia una operacion, quedaba la posibilidad de tomar la otra. En 16:04-16:21 identifica que se dio M3 y tambien M1.","",
 "La limitacion operativa es distinta: una vez tomada una variable, el orador dice que no busca otra; con TP o SL se retira del mercado (18:30-18:45). El plan mostrado indica un trade al dia y, si se operan ambas sesiones, uno por sesion (20:05-20:30). La coocurrencia no autoriza a apilar operaciones.","",
 "## Matriz de escenarios basada en la fuente 2026","",
 "| Modelo | Condicion descrita | Secuencia resumida | Direccion/contexto |",
 "|---|---|---|---|",
 "| M1 | Apertura con manipulacion/toma de liquidez | Liquidez -> reaccion a POI/FVG -> IFVG -> objetivo claro | Ejemplo temprano 09:30-10:00 ET; M1/M2 idealmente a favor de tendencia |",
 "| M2 | No hubo entrada valida de M1; hubo expansion | Expansion -> retroceso a POI/FVG -> continuacion con IFVG | M1/M2 idealmente a favor de tendencia; ejemplo POI 5m FVG -> 1m IFVG sell |",
 "| M3 | Expansion sin buena entrada de continuacion | Retroceso -> toma de liquidez -> reaccion a FVG/POI -> IFVG -> FVGs no alcanzados como objetivo | Un ejemplo 20-ago es long 30s con contexto global mas bajista; no generalizar |",
 "",
 "Si las condiciones generales son malas, no operar (12:21-12:39).","",
 "## Evidencia nueva que corrige la lectura de precedencia","",
 "- 13:20-13:27: dos variables se presentaron en el mismo dia; perder una oportunidad no elimina necesariamente la siguiente.",
 "- 16:04-16:21: el orador identifica que se dio la tercera variable y tambien la primera. Describe M1 como una venta a favor de la tendencia bajista.",
 "- 18:30-18:45: si ya se tomo una variable al inicio, no se sigue buscando otra; con TP o SL se abandona el mercado.",
 "- 19:29-19:30: el orador dice que lo ideal es que M1 y M2 vayan a favor de la tendencia. Se conserva como preferencia expresada, no como veto matematico universal.","",
 "La lectura correcta es: M1/M2/M3 son escenarios con orden de evaluacion, pueden coocurrir en la jornada, pero la ejecucion respeta el limite de una operacion por dia/sesion y la salida despues de TP o SL.","",
 "## Contexto HTF, temporalidades y POI","",
 "- 13:28-13:53: si la entrada se ejecuta en 1m, el orador pide comprender la tendencia/contexto de 1H, 4H y 15m.",
 "- M3: el ejemplo 20-ago esta visualmente en 30s. No se debe convertir la referencia a 1m en un timeframe universal de ejecucion.",
 "- M2: el ejemplo 17:18-17:45 usa FVG de 5m como POI y un IFVG de 1m para venta; se menciona un unico FVG en el camino al objetivo. Es un ejemplo concreto, no una regla universal de temporalidades ni un algoritmo general de ranking de FVG.",
 "- M3: el ejemplo long contradirreccional 20-ago es una ilustracion; no define una excepcion general a la tendencia ni un override de Daily Bias.","",
 "## Calidad de transcripcion y cotejo","",
 "El audio original esta adquirido. La transcripcion de Descript y los subtitulos espanoles de YouTube son procesos automaticos, no verificacion humana. Se detectan errores ASR: Descript puede renderizar IFVG como IFBG y el FVG de 5 minutos como una frase semejante a 4H; los subtitulos y el frame 4K de 5m resuelven el segundo caso. No se presenta el texto ASR como transcripcion literal verificada.","",
 "## Pendientes que no se resuelven con este refinamiento","",
 "- Verificacion humana del audio.",
 "- Replay 1H/4H continuo y emparejado con las entradas.",
 "- Precios exactos y limites seleccionados de swing/POI.",
 "- Regla general de seleccion entre varios FVG.",
 "- Elegibilidad general de M3 y relacion con Daily Bias.",
 "- Invalidation IFVG 2026: cuerpo vs mecha.",
 "- Replay fuente-cotejado de los seis eventos locales.","",
 "F01-07 permanece parcial. No se modifican detectores, senales, backtests ni ejecucion real.","",
 "## Activos y hashes de fuente",""
 ]
 for x in d["source_assets"]:
  lines.append(f"- {x['path']} - {x['bytes']} bytes; SHA-256 {x['sha256']}.")
 lines += ["","Referencias visuales: reports/fede_definitive_2026_primary_visual_evidence_2026-12-05/manifest.json; reports/fede_definitive_2026_model3_context_sequence_2026-12-05/manifest.json; reports/fede_definitive_2026_model2_poi_visual_evidence_2026-12-05/manifest.json.",""]
 return "\n".join(lines)

def main():
 d=build_audit()
 OUT_JSON.parent.mkdir(parents=True,exist_ok=True)
 OUT_JSON.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 OUT_MD.write_text(render_markdown(d),encoding="utf-8")
 print(json.dumps(d["summary"],ensure_ascii=False,sort_keys=True))
 print("SOURCE_ASSETS",json.dumps(d["source_assets"],ensure_ascii=False))

if __name__=="__main__": main()
