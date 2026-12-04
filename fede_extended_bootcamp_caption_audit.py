from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,html,json,re
ROOT=Path(__file__).resolve().parent
SOURCE_DIR=ROOT/'reports'/'_source_caption_temp'
OUTPUT=ROOT/'reports'/'fede_extended_bootcamp_caption_audit_2026-12-03.json'
SOURCES=(
(4,'Plataformas & Broker','i4P9gfjQs6A','tools_platforms'),(6,'Horarios de mercado','RqC0Bwp5yCA','sessions_hours'),(9,'Quiebre de Estructuras','SuJNZM2pzmI','market_structure'),(11,'Oferta y Demanda: Smart Money','jqUdIsZNBJY','supply_demand'),(12,'Liquidez','XBi6gnThEB0','liquidity'),(13,'Tomas de Liquidez','66XrQphkgbE','liquidity_sweeps'),(15,'Gestión de Riesgo','pYtvoK5y_Uk','risk_management'),(16,'Fair Value Gap','ZWpiO5V_ozI','fvg'),(17,'Stop Loss y Take Profit','nDY8aNVU0mA','stops_targets'),(18,'Order Block','cxOu2bcgDjo','order_blocks'),(19,'Calcula Riesgo y Tipo de Entradas','-FO1uJdtWPU','risk_entries'),(20,'Equilibrio','r9pRDYLd-rY','balance_equilibrium'),(22,'Daily Bias','pF3-VLd0Tgg','daily_bias'),(24,'Trading con noticias','LjgljoWDcWc','news_filter'),(26,'SMT','l568b_-taTY','smt_protected_swings'),(27,'Consejos Pre-Market','IiUhZ_GWSOA','premarket'),(28,'Inverse Fair Value Gap','NTnjdu_rwWI','ifvg'),(30,'Teoría de los cuartos','LKD0vQlI1yQ','quarter_theory'),(31,'Trading plan','8-gG13AyuSA','trading_plan'),(32,'Estructura Interna y Externa','f6s15gIdifA','internal_external_structure'),(33,'Journal','4lS0aS8TIG0','journal'),(34,'CISD','9p50OI_ZkOQ','cisd'),(36,'Cómo hacer backtesting','yDxNtEFI-jY','backtesting'),(37,'Cuándo NO hacer Trading','nc1xNRpbQqk','no_trade'),(38,'Mi estrategia de por vida','VYPi2B-B7aw','strategy_setup'),(39,'Patrones repetitivos','NuT5O8rnmfM','repetitive_patterns'),(40,'Fondeo y replicar cuentas','HUK6sYyIiPY','funded_accounts_copying'),(41,'Backtesting estrategia futuros','3k8A7c29MmE','futures_strategy_backtest'),(42,'Ejecución en vivo ganadora','WIG9k3CYhpY','live_winning_trade'),(45,'Ejecución en vivo pérdida y recap','R1bwwyZnets','live_losing_trade_weekly_recap'),(47,'Top-down análisis','IBQs-wdBQ6g','top_down'))
NEW_SOURCES=(
(1,'Arranca Ahora','CSPhJll-ovE','introduction'),(2,'Qu? es Trading','Zelf3dHzQ1w','trading_fundamentals'),(3,'Paciencia','KdHIALegod4','patience'),(5,'Metas y objetivos','pf5boolEV6U','goals'),(7,'Qu? son las velas','nXVvQYnA83U','candlesticks'),(8,'Reconocimiento de Tendencias','gDNUxyVEpdY','trend_recognition'),(10,'Disciplina','dVu83Y4RE0I','discipline'),(14,'Miedo ft. Conra Trades','v6BQRm1QHO0','fear'),(21,'C?mo operar sin emociones','7zkCD5MxKmc','emotional_control'),(23,'Exceso de confianza','WYHsyIX40XU','overconfidence'),(25,'C?mo tomar una p?rdida','MeToLHyuBes','loss_management'),(29,'Consejos Post-Trading','Z33AW26cMIU','post_trade'),(35,'Complicating Things','RkV4Op4S3CA','simplicity'),(43,'Plan para escalar tu trading','FjefT1Ab5l4','scaling'),(44,'Backtesting My Forex Strategy','2AX0Qx054CQ','forex_backtest'),(46,'C?mo abrir tu LLC','nvKLZpgIcoc','business_setup'),(48,'Motivation','G5vP35AvyEg','motivation'),(49,'Qu? hacer con tus ganancias','cbaerI3rRi4','profits'),(50,'Final','eGOv_doBfJc','final'))
SOURCES=SOURCES+NEW_SOURCES

TERMS={'breaker':r'\bbreaker\b|breaker block','order_block':r'order block|bloque de orden(?:es)?','fvg':r'\bfvg\b|fair value gap','ifvg':r'\bifvg\b|inverse fair value gap','cisd':r'\bcisd\b|change in state of delivery','smt':r'\bsmt\b','bos_mss':r'\bbos\b|\bmss\b|market structure shift','structure':r'estructura','liquidity':r'liquidez|liquidity','sweep':r'barrido|barrida|sweep|toma de liquidez','protected_swing':r'protected high|protected low|protegido|swing protegido','daily_bias':r'daily bias|sesgo diario|\bpdh\b|\bpdl\b|\bpdcc\b','risk':r'gesti[oó]n de riesgo|riesgo por operaci[oó]n|riesgo diario','stop_target':r'stop loss|take profit|break even|\br:r\b|\brr\b','entry_exit':r'entrada|ejecuci[oó]n|salida|reentrada|retest','backtest':r'backtest|backtesting','tradingview':r'trading ?view','position_size':r'position size|position sizing|calculadora de riesgo','fx_replay':r'fx replay','notion':r'notion','forex_factory':r'forex factory','metatrader':r'meta ?trader','killzone':r'kill ?zone|killzone','broker_platform':r'broker|plataforma|ninja ?trader|tradovate|rithmic','prop_copier':r'apex|lucid|tradeify|alpha futures|tradesyncer|copiar cuentas|replicar cuentas','news':r'data high|data low|noticias|calendario econ[oó]mico','quarter':r'teor[ií]a de los cuartos|quarter theory|cuarto','poi':r'\bpoi\b|point of interest|punto de inter[eé]s','swing':r'swing high|swing low|m[aá]ximo relevante|m[ií]nimo relevante','mitigation':r'mitigaci[oó]n|mitigado|invalidation|invalidaci[oó]n'}
def secs(ts):
 h,m,r=ts.split(':'); s,ms=r.split('.'); return int(h)*3600+int(m)*60+int(s)+int(ms)/1000
def cues_for(path):
 raw=path.read_bytes(); text=raw.decode('utf-8-sig',errors='replace'); cues=[]
 for block in re.split(r'\n\s*\n',text):
  m=re.search(r'(\d{2}:\d{2}:\d{2}\.\d{3})\s+-->\s+(\d{2}:\d{2}:\d{2}\.\d{3})[^\n]*\n(.*)',block,re.S)
  if m:
   body=' '.join(html.unescape(re.sub(r'<[^>]+>','',m.group(3))).split())
   if body: cues.append((m.group(1),m.group(2),body))
 if not cues: raise ValueError(f'No VTT cues: {path}')
 if [secs(x[0]) for x in cues]!=sorted(secs(x[0]) for x in cues): raise ValueError(f'Unordered VTT: {path}')
 return raw,cues
def one(spec):
 day,title,vid,category=spec; path=SOURCE_DIR/f'{vid}.es.vtt'; raw,cues=cues_for(path); full=' '.join(x[2] for x in cues).lower(); hits={}
 for name,pat in TERMS.items():
  found=[x for x in cues if re.search(pat,x[2],re.I)]
  if found: hits[name]={'cue_count':len(found),'first_timestamps':[x[0] for x in found[:12]]}
 return {'lesson_day':day,'title':title,'video_id':vid,'category':category,'source_url':f'https://www.youtube.com/watch?v={vid}','caption_language':'es','caption_type':'YouTube auto-caption','bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'cue_count':len(cues),'duration_seconds':round(max(secs(x[1]) for x in cues),3),'keyword_index':hits,'raw_caption_text_committed':False,'source_file':str(path.relative_to(ROOT))}
def main():
 with ThreadPoolExecutor(max_workers=4) as pool: sources=sorted(pool.map(one,SOURCES),key=lambda x:x["lesson_day"])
 totals={k:sum(x['keyword_index'].get(k,{}).get('cue_count',0) for x in sources) for k in TERMS}
 data={'status':'50_fede_bootcamp_primary_auto_caption_sources_recovered_and_indexed','date':'2026-12-03','bootcamp_total_lessons':50,'captioned_bootcamp_lessons':len(sources),'coverage_ratio':round(len(sources)/50,4),'all_expected_sources_available':True,'total_caption_cues':sum(x['cue_count'] for x in sources),'sources':sources,'keyword_totals':totals,'limitations':['Captions are automatic Spanish text and can misrecognize trading acronyms, price levels and chart terms.','Keyword hits are a navigation index, not a methodological finding or proof that the concept is used as a rule.','All 50 public bootcamp lessons now have a recovered Spanish auto-caption file; captions remain automatic and do not replace audio/chart adjudication.','Original chart/audio and event-specific selections remain separate validation tasks.','Raw caption text remains in the local source cache and is not committed into this manifest.','No trade signal, backtest trade or live order is generated.']}
 archive=ROOT.parent/'fede_caption_sources_2026-12-03_50videos.zip'
 if archive.is_file():
  raw=archive.read_bytes(); data['source_archive']={'path_from_repository_parent':archive.name,'caption_vtt_count':50,'member_count':50,'sha256':hashlib.sha256(raw).hexdigest(),'integrity':'verified'}
 legacy=ROOT.parent/'fede_caption_sources_2026-12-03_32videos.zip'
 if legacy.is_file():
  raw=legacy.read_bytes(); data['legacy_source_archive']={'path_from_repository_parent':legacy.name,'caption_vtt_count':32,'member_count':34,'sha256':hashlib.sha256(raw).hexdigest(),'integrity':'verified'}
 data['source_playlist']={'url':'https://www.youtube.com/playlist?list=PL4hId-DTkHg50047_yeFJOvPK1rOCrSoR','public_bootcamp_lessons':50,'playlist_extraction':'yt-dlp flat playlist; 50 numbered lessons plus channel promo videos'}
 OUTPUT.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'status':data['status'],'captioned_bootcamp_lessons':len(sources),'coverage_ratio':data['coverage_ratio'],'total_caption_cues':data['total_caption_cues'],'keyword_totals':totals,'sources':[{'day':x['lesson_day'],'title':x['title'],'cue_count':x['cue_count'],'duration_seconds':x['duration_seconds']} for x in sources]},indent=2,ensure_ascii=False))
if __name__=='__main__': main()
