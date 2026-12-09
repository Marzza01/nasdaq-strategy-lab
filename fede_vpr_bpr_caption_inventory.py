"""Inventory literal caption spellings only, not semantic or audio adjudication."""
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "Fede/Source_Library/IFVG_Playlist_2024"
REPORT = ROOT / "reports/fede_vpr_bpr_caption_inventory_2026-12-08.json"
TOKEN = re.compile(r"(?<!\w)(?:([vb])\s*[.\-]?\s*p\s*[.\-]?\s*r|(balanced price range|balance price range|rango de precio equilibrado))(?!\w)", re.I)


def seconds(value):
    h,m,s = value.split(":")
    return int(h)*3600 + int(m)*60 + float(s)


def build_inventory(source=SOURCE):
    tracks = []
    for p in sorted(source.glob("*.vtt")):
        raw = p.read_bytes()
        groups = []
        matching_cues = 0
        for block in re.split(r"\n\s*\n", raw.decode("utf-8-sig").replace("\r\n","\n")):
            lines = block.splitlines()
            idx = next((i for i,l in enumerate(lines) if "-->" in l), None)
            if idx is None:
                continue
            stamp = lines[idx].split()[0]
            start = seconds(stamp)
            body = html.unescape(re.sub(r"<[^>]+>", "", " ".join(lines[idx+1:])))
            labels = sorted({m.group(1).upper()+"PR" if m.group(1) else "EXPANSION_TEXT" for m in TOKEN.finditer(body)})
            if labels:
                matching_cues += 1
            for label in labels:
                # Group neighboring rolling captions, not independent spoken utterances.
                prior = next((g for g in reversed(groups) if g["label"] == label), None)
                if prior is not None and start-seconds(prior["last_cue_start"]) <= 8:
                    prior["last_cue_start"] = stamp
                    prior["matching_cues"] += 1
                else:
                    groups.append({"label":label,"first_cue_start":stamp,"last_cue_start":stamp,"matching_cues":1})
        tracks.append({"video_id":p.name.split(".")[0],"file":p.name,"sha256":hashlib.sha256(raw).hexdigest(),"matching_cues":matching_cues,"groups":groups})
    counts = {label:sum(g["label"]==label for t in tracks for g in t["groups"]) for label in ("VPR","BPR","EXPANSION_TEXT")}
    return {"scope":"27 recovered historical IFVG Spanish automatic caption tracks",
        "track_count":len(tracks),"matching_tracks":sum(bool(t["groups"]) for t in tracks),
        "matching_cues":sum(t["matching_cues"] for t in tracks),"group_counts":counts,
        "grouping":"same literal label, cue starts at most 8 seconds apart; rolling-caption grouping, not speech adjudication",
        "tracks":tracks,"human_audio_verified":False,"semantic_distinction_confirmed":False,
        "semantic_equivalence_confirmed":False,"geometry_confirmed":False,
        "detector_authorized":False,"definitive_2026_rule_confirmed":False}


if __name__ == "__main__":
    REPORT.write_text(json.dumps(build_inventory(),indent=2)+chr(10),encoding="utf-8")
