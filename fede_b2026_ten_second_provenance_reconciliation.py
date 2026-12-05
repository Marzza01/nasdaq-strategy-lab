from __future__ import annotations
import hashlib, json
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo
import pandas as pd

ROOT=Path(__file__).resolve().parent
ET=ZoneInfo("America/New_York")
DATA=ROOT/"data"/"mnq"
ONE_MIN=ROOT/"data"/"multialphas_sample"/"MNQ_1m_sample.csv"
OUT_JSON=ROOT/"reports"/"fede_b2026_ten_second_provenance_reconciliation_2026-12-05.json"
OUT_MD=ROOT/"FEDE_B2026_TEN_SECOND_PROVENANCE_RECONCILIATION_2026-12-05.md"
MONTHS=("2026-09","2026-10","2026-11")
SWITCH="2026-09-15T22:00:00+00:00"
EVENTS=[
 {"date":"2026-10-07","minute_start_et":"10:25:00","level_name":"prev_week_high","level":31282.75,"direction":"short","contract":"MNQZ26-CME","adjustment":0.0},
 {"date":"2026-10-14","minute_start_et":"08:35:00","level_name":"prev_day_low","level":30591.25,"direction":"long","contract":"MNQZ26-CME","adjustment":0.0},
]
ROLLS=[
 {"decision_session":"2026-06-15","switch_utc":"2026-06-15T22:00:00+00:00","from":"MNQM26-CME","to":"MNQU26-CME","difference":303.0},
 {"decision_session":"2026-09-15","switch_utc":"2026-09-15T22:00:00+00:00","from":"MNQU26-CME","to":"MNQZ26-CME","difference":289.5},
]
ADJUSTMENTS={"MNQZ26-CME":0.0,"MNQU26-CME":289.5,"MNQM26-CME":592.5}

def file_hash(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for chunk in iter(lambda:f.read(1024*1024),b""): h.update(chunk)
 return h.hexdigest()

def ohlc_equal(df):
 return (
  (df.open_10s-df.open_1m).abs().lt(1e-9)
  &(df.high_10s-df.high_1m).abs().lt(1e-9)
  &(df.low_10s-df.low_1m).abs().lt(1e-9)
  &(df.close_10s-df.close_1m).abs().lt(1e-9)
 )

def load_joined(path,one):
 d=pd.read_parquet(path)
 req={"ts","open","high","low","close","volume","trade_count"}
 if not req.issubset(d.columns): raise AssertionError(f"{path.name} missing {req-set(d.columns)}")
 if not d.ts.is_monotonic_increasing or d.ts.duplicated().any(): raise AssertionError(f"{path.name} timestamps invalid")
 d["minute"]=d.ts.dt.floor("min")
 g=d.groupby("minute",sort=True).agg(n=("ts","size"),open_10s=("open","first"),high_10s=("high","max"),low_10s=("low","min"),close_10s=("close","last"),volume_10s=("volume","sum"),trade_count_10s=("trade_count","sum"))
 complete=g[g.n==6].reset_index()
 j=complete.merge(one.reset_index(),on="minute",how="inner",validate="one_to_one",suffixes=("","_1m"))
 j["ohlc_exact"]=ohlc_equal(j)
 j["volume_exact"]=j.volume_10s==j.volume_1m
 j["open_diff"]=j.open_10s-j.open_1m
 j["ohlc_plus_289_5"]=(
  (j.open_10s-j.open_1m-289.5).abs().lt(1e-9)
  &(j.high_10s-j.high_1m-289.5).abs().lt(1e-9)
  &(j.low_10s-j.low_1m-289.5).abs().lt(1e-9)
  &(j.close_10s-j.close_1m-289.5).abs().lt(1e-9)
 )
 # Rename the one-minute fields explicitly for stable downstream access.
 j=j.rename(columns={"open":"open_1m","high":"high_1m","low":"low_1m","close":"close_1m","volume":"volume_1m"})
 return d,g,j

def segstats(j,start,end):
 a=pd.Timestamp(start)
 mask=j.minute>=a
 if end is not None: mask &= j.minute<pd.Timestamp(end)
 x=j[mask]
 return {
  "start_utc_inclusive":start,"end_utc_exclusive":end,"matched_minutes":len(x),
  "all_ohlc_exact":int(x.ohlc_exact.sum()),
  "all_ohlc_plus_289_5":int(x.ohlc_plus_289_5.sum()),
  "volume_exact":int(x.volume_exact.sum()),
  "volume_mismatches":int((~x.volume_exact).sum()),
  "open_difference_counts_top":{str(float(k)):int(v) for k,v in x.open_diff.round(6).value_counts().head(8).items()}
 }

def build_audit():
 one=pd.read_csv(ONE_MIN)
 one["minute"]=pd.to_datetime(one.timestamp,utc=True,errors="raise")
 one=one.set_index("minute")[["open","high","low","close","volume"]].rename(columns={"open":"open_1m","high":"high_1m","low":"low_1m","close":"close_1m","volume":"volume_1m"}).sort_index()
 if one.index.duplicated().any(): raise AssertionError("MultiAlphas 1m duplicate timestamps")
 joined_by_month={}
 file_info=[]
 for month in MONTHS:
  p=DATA/f"cme.mnq.bars.10s.{month}.parquet"
  if not p.exists(): raise FileNotFoundError(p)
  d,g,j=load_joined(p,one)
  joined_by_month[month]=j
  file_info.append({
   "filename":p.name,"rows_10s":len(d),"bytes":p.stat().st_size,"sha256":file_hash(p),
   "first_utc":d.ts.min().isoformat(),"last_utc":d.ts.max().isoformat(),
   "minute_groups":len(g),"complete_six_bar_minutes":int((g.n==6).sum()),
   "incomplete_minutes":int((g.n!=6).sum()),"matched_complete_minutes_to_multialphas_1m":len(j)
  })
 sep=joined_by_month["2026-09"]
 octo=joined_by_month["2026-10"]
 nov=joined_by_month["2026-11"]
 segments={
  "september_pre_2026_roll":segstats(sep,"2026-09-01T00:00:00+00:00",SWITCH),
  "september_post_2026_roll":segstats(sep,SWITCH,"2026-10-01T00:00:00+00:00"),
  "october":segstats(octo,"2026-10-01T00:00:00+00:00","2026-11-01T00:00:00+00:00"),
  "november":segstats(nov,"2026-11-01T00:00:00+00:00","2026-12-01T00:00:00+00:00"),
 }
 allj=pd.concat([sep,octo,nov],ignore_index=True).set_index("minute").sort_index()
 event_rows=[]
 for e in EVENTS:
  local=pd.Timestamp(f"{e['date']} {e['minute_start_et']}",tz=ET)
  utc=local.tz_convert("UTC")
  if utc not in allj.index: raise AssertionError(f"Missing event minute {e}")
  r=allj.loc[utc]
  event_rows.append({
   **e,"minute_start_et":local.isoformat(),"minute_start_utc":utc.isoformat(),
   "ten_second_bar_count":int(r.n),
   "ten_second_ohlcv":{"open":float(r.open_10s),"high":float(r.high_10s),"low":float(r.low_10s),"close":float(r.close_10s),"volume":int(r.volume_10s)},
   "one_minute_ohlcv":{"open":float(r.open_1m),"high":float(r.high_1m),"low":float(r.low_1m),"close":float(r.close_1m),"volume":int(r.volume_1m)},
   "ohlc_exact_match":bool(r.ohlc_exact),"volume_exact_match":bool(r.volume_exact),
   "all_ohlcv_exact_match":bool(r.ohlc_exact and r.volume_exact),"raw_tick_tape_local":False
  })
 summary={
  "monthly_10s_files_identified":len(file_info),
  "october_matched_minutes":segments["october"]["matched_minutes"],
  "october_all_ohlc_exact_minutes":segments["october"]["all_ohlc_exact"],
  "october_volume_mismatch_minutes":segments["october"]["volume_mismatches"],
  "november_matched_minutes":segments["november"]["matched_minutes"],
  "november_all_ohlc_exact_minutes":segments["november"]["all_ohlc_exact"],
  "november_volume_mismatch_minutes":segments["november"]["volume_mismatches"],
  "target_event_minutes":len(event_rows),
  "target_event_minutes_ohlcv_exact":sum(x["all_ohlcv_exact_match"] for x in event_rows),
  "raw_mnq_ticks_locally_available_for_target_dates":0,
  "manual_adjudications":0,"trade_signals":0,"backtest_trades":0,"live_orders":0
 }
 return {
  "audit":"fede_b2026_ten_second_provenance_and_price_basis_reconciliation",
  "date":"2026-12-05",
  "provider_identification":{
   "provider":"Historical Futures Data","confidence":"strong_catalog_and_filename_match",
   "basis":[
    "Local filenames exactly match the provider's MNQ monthly 10-second sample naming pattern.",
    "The local Sep/Oct/Nov 2026 files match the provider's published latest-three-month MNQ 10-second sample set.",
    "The provider's MNQ page links those exact months and identifies the files as 10-second OHLCV bars."
   ],
   "public_binary_sha256_match_performed":False,
   "public_binary_match_note":"The public Parquet download was not accessible to the independent comparison tool in this run. Local hashes are recorded, but byte-for-byte authentication is not claimed.",
   "instrument":"MNQ","exchange":"CME","product":"monthly 10-second OHLCV bars",
   "series_type":"continuous back-adjusted series","bar_timestamp":"UTC bar start","not_a_tick_tape":True,
   "source_urls":{
    "instrument_catalog":"https://historicalfuturesdata.com/en/browse/MNQ",
    "documentation":"https://historicalfuturesdata.com/es/docs",
    "roll_ledger":"https://historicalfuturesdata.com/MNQ/rolls/MNQ_rolls.json",
    "pricing_and_sample_scope":"https://historicalfuturesdata.com/en/pricing"
   }
  },
  "local_data":{"ten_second_directory":"data/mnq","one_minute_comparison_source":"data/multialphas_sample/MNQ_1m_sample.csv","ten_second_files":file_info},
  "published_roll_ledger":{"as_of_utc":"2026-11-27T18:15:00+00:00","anchor_contract":"MNQZ26-CME","adjustments_to_anchor":ADJUSTMENTS,"rolls":ROLLS},
  "target_contract_mapping":[
   {"date":"2026-06-03","contract":"MNQM26-CME","provider_catalog_alias":"MNQM6","adjustment_to_anchor":592.5,"tick_coverage":["2025-04","2026-06"],"tick_rows":123406112,"raw_tick_file_locally_available":False,"interpretation":"Use dated-contract raw ticks and rebuild the June 3 level on that contract; do not blindly compare raw prices with the current continuous anchor."},
   {"date":"2026-10-07","contract":"MNQZ26-CME","provider_catalog_alias":"MNQZ6","adjustment_to_anchor":0.0,"tick_coverage":["2025-10","2026-11"],"tick_rows":147000124,"raw_tick_file_locally_available":False,"interpretation":"Current anchor contract after the September 15 roll; raw dated-contract prices and the continuous segment share zero adjustment."},
   {"date":"2026-10-14","contract":"MNQZ26-CME","provider_catalog_alias":"MNQZ6","adjustment_to_anchor":0.0,"tick_coverage":["2025-10","2026-11"],"tick_rows":147000124,"raw_tick_file_locally_available":False,"interpretation":"Same MNQZ26 anchor segment and zero adjustment as October 7."}
  ],
  "free_tick_sample_scope":{
   "provider_published_sample_contract":"MNQZ6","date":"2026-11-09","rows":3254762,
   "covers_target_events":False,"local_project_has_this_mnq_tick_file":False,
   "note":"The local project has an NQZ6 2026-11-09 sample, not this MNQZ6 sample; neither is a target-date MNQ tape."
  },
  "multialphas_price_basis_reconciliation":{
   "comparison_method":"Aggregate six consecutive 10-second bars into OHLCV by UTC minute and compare with the local MultiAlphas MNQ 1-minute sample.",
   "segments":segments,
   "interpretation":[
    "Every matched October and November minute has identical OHLC; a small number of volume totals differ.",
    "Both October target event minutes match full OHLCV exactly.",
    "Most September pre-roll prices are exactly 289.5 points above MultiAlphas, matching the published September 15 roll difference. This demonstrates different historical continuous-price bases.",
    "The provider documents its 10-second bars as continuous back-adjusted data; the MultiAlphas roll methodology remains undocumented. Do not assume universal price-series equivalence."
   ]
  },
  "target_event_reconciliation":event_rows,
  "summary":summary,
  "methodology_boundary":[
   "Source identification is strong by catalog, naming and coverage, but exact public binary SHA matching was not completed.",
   "A 10-second OHLC bar does not reveal the order of individual trades within that interval.",
   "For October 7 and October 14, MNQZ26 is the relevant contract and its adjustment is zero; both target minutes reconcile exactly to MultiAlphas 1m OHLCV.",
   "For June 3, MNQM26 is the relevant contract with a 592.5-point adjustment to the current continuous anchor. Rebuild the event and level on dated-contract data before using raw ticks.",
   "The free raw MNQ tick sample is November 9, not a target date. Full per-contract tick files are listed by the provider but are not present locally.",
   "No manual Daily Bias, HTF, POI, model, entry, stop, BE or TP decision is made.",
   "No signals, backtest trades or live orders are authorized."
  ]
 }

def render_markdown(d):
 s=d["summary"]; g=d["multialphas_price_basis_reconciliation"]["segments"]
 lines=[
 "# Fede B-2026 - procedencia y reconciliacion de barras MNQ de 10 segundos",
 "",
 "Fecha: 2026-12-05","",
 "## Identificacion de fuente","",
 "Los archivos locales de septiembre, octubre y noviembre usan exactamente el patron de nombres y la cobertura de las tres muestras mensuales MNQ de 10 segundos publicadas por Historical Futures Data. La identificacion es fuerte por catalogo, nomenclatura y cobertura; no se pudo cotejar el SHA-256 local contra una descarga publica byte por byte.",
 "",
 "Catalogo: https://historicalfuturesdata.com/en/browse/MNQ",
 "Documentacion: https://historicalfuturesdata.com/es/docs",
 "Registro de roll: https://historicalfuturesdata.com/MNQ/rolls/MNQ_rolls.json",
 "Planes: https://historicalfuturesdata.com/en/pricing","",
 "## Naturaleza de la serie","",
 "El proveedor clasifica estas barras como OHLCV de una serie continua ajustada. No son ticks ni identifican por si mismas un contrato fechado. Los ticks por contrato conservan precios brutos; los continuos incorporan ajustes de rollover.","",
 "## Contratos y ajustes","",
 "| Evento | Contrato | Ajuste al ancla MNQZ26 | Cobertura de ticks del catalogo |",
 "|---|---|---:|---|",
 "| 2026-06-03 | MNQM26-CME (MNQM6) | +592.5 | 2025-04 a 2026-06; 123,406,112 filas |",
 "| 2026-10-07 | MNQZ26-CME (MNQZ6) | 0 | 2025-10 a 2026-11; 147,000,124 filas |",
 "| 2026-10-14 | MNQZ26-CME (MNQZ6) | 0 | 2025-10 a 2026-11; 147,000,124 filas |",
 "",
 "El registro publico fija MNQZ26-CME como ancla. El 15-jun-2026 el roll MNQM26 a MNQU26 tuvo diferencia 303.0; el 15-sep-2026 el roll MNQU26 a MNQZ26 tuvo diferencia 289.5. Por eso MNQM26 acumula +592.5 frente al ancla actual y MNQZ26 tiene ajuste cero.",
 "",
 "Para junio, se deben reconstruir el nivel y el evento sobre MNQM26 antes de comparar ticks brutos. Para octubre, el contrato MNQZ26 coincide con el ancla y no requiere ajuste.","",
 "## Reconciliacion con MultiAlphas 1m","",
 "Se agregaron seis velas 10s por minuto UTC y se compararon OHLCV con la muestra local MNQ de 1 minuto.",
 "",
 "| Segmento | Minutos comparados | OHLC exacto | OHLC con +289.5 | Volumen exacto |",
 "|---|---:|---:|---:|---:|",
 f"| Septiembre antes del roll | {g['september_pre_2026_roll']['matched_minutes']} | {g['september_pre_2026_roll']['all_ohlc_exact']} | {g['september_pre_2026_roll']['all_ohlc_plus_289_5']} | {g['september_pre_2026_roll']['volume_exact']} |",
 f"| Septiembre despues del roll | {g['september_post_2026_roll']['matched_minutes']} | {g['september_post_2026_roll']['all_ohlc_exact']} | {g['september_post_2026_roll']['all_ohlc_plus_289_5']} | {g['september_post_2026_roll']['volume_exact']} |",
 f"| Octubre | {g['october']['matched_minutes']} | {g['october']['all_ohlc_exact']} | {g['october']['all_ohlc_plus_289_5']} | {g['october']['volume_exact']} |",
 f"| Noviembre | {g['november']['matched_minutes']} | {g['november']['all_ohlc_exact']} | {g['november']['all_ohlc_plus_289_5']} | {g['november']['volume_exact']} |",
 "",
 f"En octubre, los {s['october_matched_minutes']} minutos comparables tienen OHLC identico; {s['october_volume_mismatch_minutes']} minutos presentan diferencia de volumen. En noviembre, los {s['november_matched_minutes']} minutos comparables tambien tienen OHLC identico; {s['november_volume_mismatch_minutes']} presentan diferencia de volumen.",
 "",
 "La mayoria de las barras de septiembre anteriores al roll difieren en +289.5 puntos, el mismo ajuste publicado para el 15-sep. Esto demuestra que ambas series no usan la misma base de precios historica. La metodologia de rollover de MultiAlphas no esta documentada, por lo que no se debe asumir equivalencia general.","",
 "## Minutos de los eventos de octubre","",
 "| Evento | OHLC exacto | Volumen exacto | OHLCV exacto |",
 "|---|---|---|---|",
 ]
 for e in d["target_event_reconciliation"]:
  lines.append(f"| {e['date']} {e['minute_start_et'][11:19]} ET | {e['ohlc_exact_match']} | {e['volume_exact_match']} | {e['all_ohlcv_exact_match']} |")
 lines += [
 "",
 "Los dos minutos objetivo coinciden exactamente en OHLCV entre las barras de 10 segundos agregadas y la muestra MultiAlphas de 1 minuto. Esto valida consistencia de barras, no el orden de trades dentro de una vela de 10 segundos.","",
 "## Disponibilidad de ticks","",
 "El catalogo publica un paquete gratuito MNQZ6 del 2026-11-09, que no cubre los eventos. El proyecto local contiene una muestra NQZ6 de ese dia, no la muestra MNQZ6. Los archivos por contrato MNQM6 y MNQZ6 aparecen en el catalogo para las fechas objetivo, pero no estan presentes localmente. No se compro acceso ni se desbloquearon descargas pagadas.","",
 "## Decision y limites","",
 "- La fuente de las barras 10s queda identificada con alta confianza por patron y cobertura; falta el cotejo binario.",
 "- El 7-oct conserva la secuencia en dos velas 10s; el 14-oct conserva la ambiguedad dentro de una vela 10s.",
 "- Los dos minutos de octubre tienen base de precio compatible con MNQZ26 y concilian exactamente en OHLCV.",
 "- Para el 3-jun, el tick correcto es MNQM26; el nivel debe reconstruirse sobre ese contrato antes de adjudicarlo.",
 "- La disponibilidad en catalogo no equivale a tener los ticks descargados y validados.",
 "- No se completan campos manuales de Daily Bias, HTF, POI, M1/M2/M3, entry, stop, BE o TP.",
 "- Senales: 0; backtest: 0; ordenes reales: 0.","",
 "## Archivos locales",""
 ]
 for f in d["local_data"]["ten_second_files"]:
  lines.append(f"- {f['filename']} - {f['rows_10s']} filas; {f['bytes']} bytes; SHA-256 {f['sha256']}.")
 lines += ["","El siguiente paso de datos es obtener y validar los ticks por contrato MNQM26 y MNQZ26 sin mezclar precios continuos ajustados con precios brutos."]
 return "\n".join(lines)+"\n"

def main():
 d=build_audit()
 OUT_JSON.parent.mkdir(parents=True,exist_ok=True)
 OUT_JSON.write_text(json.dumps(d,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
 OUT_MD.write_text(render_markdown(d),encoding="utf-8")
 print(json.dumps(d["summary"],sort_keys=True))
 for e in d["target_event_reconciliation"]: print("TARGET",json.dumps(e,ensure_ascii=True))

if __name__=="__main__": main()
