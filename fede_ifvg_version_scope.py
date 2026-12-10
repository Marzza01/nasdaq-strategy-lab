"""Versioned IFVG evidence; historical teaching and contextual examples are not 2026 execution rules."""
from pathlib import Path
from hashlib import sha256
import json,re,html
from fede_2026_ifvg import IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/"reports/fede_ifvg_version_scope_section206_2026-12-10.json"
TRACKS={
"rg6Pk9doyAU":("es-orig","4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed"),
"VKhWcTvovCc":("es-orig","0c512affa9d0cd7bfa3dc538099af18bcf9077631dcd740ce7a3d44137660491"),
"4pTAGalGa9U":("es-orig","6985bc7ad266c284e30a37597c509a8829aab426ff5bed096b57c47dcb38d3dc"),
"NTnjdu_rwWI":("es","dcd7b22bc148a19c12b4f2c475bf5ec176ead955c846f24c1db8a239c4d0f003"),
"IzV6U0RjU7k":("es","d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e")}
FRAMES={164:"bd94c9f97bf4be70bcc3032e20f9071ea985661d7b6aff9c7860f8000801c9ab",
729:"58fa0c84995f89157491d4f4a2f6f935a43985fca2fc1496b2796c6b53536c1d",
800:"9438312bf15eb7c1b4b5969a076a801e6a6f53de32bc609cd851bd950a166fb8"}
PARENT="fede_2026_m2_replay_step_section205_2026-12-10.json"
INTAKE="fede_2026_m3_subminute_intake_2026-12-10.json"

def hashfile(p):return sha256(p.read_bytes()).hexdigest()

def cues(b):
    out=[]
    for block in re.split(r"\n\s*\n",b.decode("utf-8-sig")):
        m=re.search(r"(\d\d):(\d\d):(\d\d)\.\d+ -->",block)
        if m:
            t=int(m[1])*3600+int(m[2])*60+int(m[3])
            s=html.unescape(re.sub(r"<[^>]*>",""," ".join(x for x in block.splitlines() if "-->" not in x and not x.isdigit()))).lower()
            out.append((t,s))
    return out

def window(rows,a,b):return " ".join(s for t,s in rows if a<=t<=b)

def summarize(tracks,frames,m2,intake):
    if set(tracks)!=set(TRACKS) or any(sha256(tracks[k]).hexdigest()!=v[1] for k,v in TRACKS.items()) or frames!=FRAMES:
        raise ValueError("Source identity mismatch")
    if IFVG_RULE_CONFIRMED_FOR_DEFINITIVE_2026 or m2["source_assertions_added"] or m2["universal_ifvg_rule_confirmed"] or m2["source_actual_execution"] is not None or intake["overlapping_inventory_files"] or intake["new_dataset_downloaded"]:
        raise ValueError("Unexpected source or data promotion")
    c={k:cues(v) for k,v in tracks.items()}
    checks=[
       ("rg6Pk9doyAU",370,383,["no sea la mecha","cierre por debajo"]),
       ("rg6Pk9doyAU",1253,1279,["por lo menos la mecha","market structor shift"]),
       ("VKhWcTvovCc",347,362,["cuerpo de vela","cerrar por debajo"]),
       ("4pTAGalGa9U",340,346,["invalidando esta zona","apenas cierra"]),
       ("NTnjdu_rwWI",164,169,["cuerpo de vela cierre"]),
       ("IzV6U0RjU7k",872,898,["primera y la tercera vela","invalidarlo"]),
       ("IzV6U0RjU7k",1184,1189,["apenas cierra esa","yo termino entrando"])]
    for k,a,b,terms in checks:
        if not all(term in window(c[k],a,b) for term in terms):
            raise ValueError("Expected contextual caption absent")
    return {"source_id":"IzV6U0RjU7k","caption_hashes":{k:v[1] for k,v in TRACKS.items()},
      "reopened_historical_frames":{str(k):v for k,v in frames.items()},
      "historical":[
        {"version":"2024 strategy","video_id":"rg6Pk9doyAU","seconds":[370,383],"scope":"explicit general body-close criterion"},
        {"version":"2024 strategy","video_id":"rg6Pk9doyAU","seconds":[1236,1285],"scope":"3m contextual bullish example; wick mentioned near IFVG and then MSS; exact referent unresolved","general_exception_certified":False},
        {"version":"2025 July","video_id":"VKhWcTvovCc","seconds":[347,362],"scope":"explicit body-close definition"},
        {"version":"2025 August","video_id":"4pTAGalGa9U","seconds":[340,346],"scope":"3m invalidation close and entry at close in example"},
        {"version":"2025 Day28","video_id":"NTnjdu_rwWI","seconds":[164,169],"scope":"written body-close definition and schematics; frame729 narrow-zone example; frame800 wick beyond/body inside"}],
      "definitive_2026":[
        {"model":"M1","scope":"contextual candle-close entry at 1184-1189s; far-edge threshold not explicit","confirmed_comparator":None},
        {"model":"M2","scope":"drawing before next candle, subsequent entry narration; source acceptance unresolved","confirmed_comparator":None},
        {"model":"M3","scope":"formation by nonoverlap of wicks, inversion concept; native source bars missing","confirmed_comparator":None}],
      "hypotheses":["strict close beyond far edge","wick crossing observed at completed bar","context/model-specific rule or distinct MSS criterion"],
      "historical_wick_exception_confirmed":False,"universal_2026_rule_confirmed":False,
      "source_assertions_added":0,"execution_authorized":False,"backtest_trades":0}

def build():
    d=ROOT/"reports/_source_caption_temp"
    tracks={k:(d/f"{k}.{v[0]}.vtt").read_bytes() for k,v in TRACKS.items()}
    frames={k:hashfile(ROOT/f"data/derived/fede_full_session/day28_primary_review/frame_{k}.jpg") for k in FRAMES}
    paths=[ROOT/"reports"/x for x in (PARENT,INTAKE)]
    r=summarize(tracks,frames,*[json.loads(p.read_text(encoding="utf-8-sig")) for p in paths])
    r["parent_report_hashes"]={p.name:hashfile(p) for p in paths}
    return r

if __name__=="__main__":
    PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8")
