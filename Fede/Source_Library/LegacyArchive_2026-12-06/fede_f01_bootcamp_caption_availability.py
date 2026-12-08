"""F01 source-availability audit; no lesson rule or audio is adjudicated."""
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
INDEX = Path("reports/fede_extended_bootcamp_caption_audit_2026-12-03.json")
OUT = Path("reports/fede_f01_bootcamp_caption_availability_2026-12-06.json")
ARCHIVE = Path("../fede_caption_sources_2026-12-03_50videos.zip")
ARCHIVE_SHA = "2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb"
TARGETS = {15:"pYtvoK5y_Uk", 17:"nDY8aNVU0mA", 19:"-FO1uJdtWPU", 37:"nc1xNRpbQqk"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(root=ROOT):
    index = json.loads((root / INDEX).read_bytes())
    archived = (root / ARCHIVE).read_bytes()
    if digest(archived) != ARCHIVE_SHA:
        raise ValueError("caption archive digest differs from documented source")
    all_rows = []
    with ZipFile(root / ARCHIVE) as archive:
        for day, video in TARGETS.items():
            rows = [s for s in index["sources"]
                    if s.get("lesson_day") == day and s.get("video_id") == video]
            if len(rows) != 1:
                raise ValueError(f"Day {day}: missing or ambiguous index identity")
            row, = rows
            source = Path(row["source_file"].replace(chr(92), "/"))
            matching = [x for x in archive.namelist()
                        if x.replace(chr(92), "/").rsplit("/", 1)[-1] == source.name]
            if len(matching) != 1:
                raise ValueError(f"Day {day}: missing or ambiguous archive identity")
            vtt = archive.read(matching[0])
            if len(vtt) != row["bytes"] or digest(vtt) != row["sha256"]:
                raise ValueError(f"Day {day}: index and archive do not match")
            if (root / source).read_bytes() != vtt:
                raise ValueError(f"Day {day}: cached caption differs from archive")
            header = vtt.decode("utf-8-sig").splitlines()[0]
            if not header.startswith("WEBVTT"):
                raise ValueError(f"Day {day}: not WebVTT")
            raw = vtt.decode("utf-8-sig")
            hints = []
            if day == 37:
                for block in re.split(r"\r?\n\s*\r?\n", raw):
                    lines = block.splitlines()
                    timing = next((line.split(" --> ")[0] for line in lines if " --> " in line), "")
                    if not ("00:11:30.000" <= timing < "00:15:05.000"):
                        continue
                    spoken = re.sub(r"<[^>]+>", " ", " ".join(lines[1:]))
                    if re.search(r"\bsplit\s+bias\b", spoken, flags=re.I):
                        hints.append(timing)
            all_rows.append({
                "day": day, "video_id": video, "caption_language": row["caption_language"],
                "caption_type": row["caption_type"], "bytes": len(vtt), "sha256": digest(vtt),
                "indexed_cue_count": row["cue_count"], "cache_matches_archive": True,
                "day37_literal_split_bias_auto_caption_starts": hints,
            })
    return {"archive_sha256": ARCHIVE_SHA, "lessons": all_rows,
            "scope": "Local Spanish ASR availability only; no human audio verification or method approval."}


if __name__ == "__main__":
    record = build()
    (ROOT / OUT).write_text(json.dumps(record, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    for lesson in record["lessons"]:
        print(lesson["day"], lesson["indexed_cue_count"], lesson["day37_literal_split_bias_auto_caption_starts"])
