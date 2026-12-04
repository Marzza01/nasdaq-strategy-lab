"""Create a timestamped provenance manifest for recovered Fede lesson captions.

Only metadata and paraphrased findings are written to the repository; raw VTT
caption text stays in the local source cache and its separately verified ZIP.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_SOURCE_DIR = ROOT / "reports" / "_source_caption_temp"
DEFAULT_OUTPUT = ROOT / "reports" / "fede_primary_caption_audit_2026-12-03.json"

SOURCE_SPECS = (
    {
        "lesson_day": 18,
        "topic": "Order Blocks",
        "video_id": "cxOu2bcgDjo",
        "key_timestamps": ["00:02:57", "00:03:51", "00:05:58", "00:06:38",
                           "00:06:50", "00:08:16", "00:08:27", "00:09:58"],
        "findings": [
            "Historical high-quality OB description: last opposite candle or candle series before the structural change.",
            "The older lesson links OB quality to an inefficiency/FVG, a BOS that produces MSS, prior liquidity taken before the return, and no prior mitigation.",
            "It distinguishes an extreme OB before the full move from a decisional OB immediately before BOS.",
            "Body-versus-wick boundaries are not fully standardized in the spoken explanation.",
            "The presenter later says he no longer trades the older wait-for-HTF-OB approach as a mandatory entry model because it can leave too few opportunities.",
        ],
        "limitations": [
            "Bootcamp-era concept; applicability as a mandatory filter in the definitive 2026 strategy is not established.",
            "Exact candle-range boundary and multi-candle series selection remain visually dependent.",
        ],
    },
    {
        "lesson_day": 22,
        "topic": "Daily Bias",
        "video_id": "pF3-VLd0Tgg",
        "key_timestamps": ["00:10:21", "00:11:10", "00:12:46", "00:13:03",
                           "00:14:45", "00:15:40", "00:16:36", "00:16:48"],
        "findings": [
            "The lesson uses the prior daily candle high/low as PDH/PDL liquidity references.",
            "PDCC is the close of the prior daily candle; the explanation compares that close and displacement with prior-day extremes and relevant swings.",
            "The premarket question is which relevant liquidity side is more plausible, followed by waiting for market behavior and lower-timeframe confirmation.",
            "Daily internal liquidity is described as a daily FVG; external liquidity as relevant daily highs/lows.",
        ],
        "limitations": [
            "PDCC is not a standalone binary Daily Bias rule.",
            "The six event-specific Daily Bias labels remain manual and unadjudicated.",
        ],
    },
    {
        "lesson_day": 32,
        "topic": "Estructura interna y externa",
        "video_id": "f6s15gIdifA",
        "key_timestamps": ["00:00:30", "00:00:48", "00:00:54", "00:01:43",
                           "00:03:21", "00:06:12"],
        "findings": [
            "In the lesson's explicit Daily-timeframe framing, internal liquidity is a three-candle FVG.",
            "External liquidity is a relevant daily swing high or swing low.",
            "The examples describe movement from external liquidity to internal liquidity and then toward another external level.",
            "The presenter also discusses using NQ/ES SMT as a confluence around external-liquidity events.",
        ],
        "limitations": [
            "The lesson does not provide a deterministic rule for selecting the relevant external swing.",
            "The Daily definitions must not be mechanically projected onto every lower timeframe without preserving the hierarchy.",
        ],
    },
    {
        "lesson_day": 34,
        "topic": "CISD",
        "video_id": "9p50OI_ZkOQ",
        "key_timestamps": ["00:00:30", "00:01:12", "00:01:48", "00:02:37",
                           "00:03:43", "00:04:10", "00:04:30", "00:05:06",
                           "00:05:12", "00:06:17", "00:09:37"],
        "findings": [
            "CISD means Change in State of Delivery and is described as a change in order-flow delivery after a liquidity sweep and reversal.",
            "The presenter says he usually marks the close of the last opposite candle before the first candle in the new direction.",
            "He also mentions the open of the relevant candle or the previous candle close as alternatives; a single universal anchor is not established.",
            "Confirmation requires a candle body close beyond the level; a wick reaching it is insufficient.",
            "A CISD can occur without a completed CHOCH/BOS, so it is an early delivery-shift cue rather than an automatic structural-break label.",
        ],
        "limitations": [
            "Auto-captions render the acronym inconsistently; the lesson title and expanded phrase identify CISD.",
            "Exact anchor and multi-candle-series selection remain unresolved pending original chart adjudication.",
        ],
    },
    {
        "lesson_day": 38,
        "topic": "Estrategia / setup A+",
        "video_id": "VYPi2B-B7aw",
        "key_timestamps": ["00:03:31", "00:03:48", "00:03:55", "00:04:25",
                           "00:04:40", "00:08:34", "00:08:48", "00:09:04",
                           "00:09:22", "00:09:29", "00:09:39", "00:09:50",
                           "00:09:53", "00:15:23", "00:16:20"],
        "findings": [
            "The lesson requires one clear FVG on the path toward the liquidity objective; if several appear, change timeframe rather than force a choice.",
            "IFVG inversion requires the candle body to close beyond the far edge.",
            "The described setup combines Daily Bias, relevant liquidity sweep, POI reaction (FVG/OB/Breaker), continuation, opposite liquidity generation, IFVG, CISD, FVG retest and SMT.",
            "The speaker calls this an eight-step breakdown although the captioned sequence contains additional elements; preserve the sequence without imposing a rigid count.",
            "Breaker is named as a possible POI category, but the lesson does not define a complete formation/invalidation/retest lifecycle.",
        ],
        "limitations": [
            "This is Bootcamp-era material; the definitive 2026 strategy takes precedence where schedule, risk or model rules differ.",
            "The visual clarity of the single FVG and the relevant POI remain manual decisions.",
        ],
    },
)


def _seconds(timestamp: str) -> float:
    hours, minutes, remainder = timestamp.split(":")
    seconds, millis = remainder.split(".")
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(millis) / 1000


def parse_vtt(path: Path) -> dict:
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig", errors="replace")
    cues = []
    for block in re.split(r"\n\s*\n", text):
        match = re.search(
            r"(\d{2}:\d{2}:\d{2}\.\d{3})\s+-->\s+"
            r"(\d{2}:\d{2}:\d{2}\.\d{3})[^\n]*\n(.*)",
            block,
            re.S,
        )
        if not match:
            continue
        start, end = match.group(1), match.group(2)
        cue_text = html.unescape(re.sub(r"<[^>]+>", "", match.group(3)))
        cue_text = " ".join(cue_text.split())
        if not cue_text:
            continue
        if _seconds(end) < _seconds(start):
            raise ValueError(f"{path.name}: cue ends before it starts")
        cues.append((start, end))

    if not cues:
        raise ValueError(f"{path.name}: no timestamped caption cues found")
    starts = [_seconds(start) for start, _ in cues]
    if starts != sorted(starts):
        raise ValueError(f"{path.name}: caption cue starts are not chronological")

    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "cue_count": len(cues),
        "first_cue_start": cues[0][0],
        "last_cue_end": cues[-1][1],
        "duration_seconds": round(max(_seconds(end) for _, end in cues), 3),
        "language": "es",
        "caption_type": "YouTube auto-caption VTT",
    }


def build_manifest(source_dir: Path = DEFAULT_SOURCE_DIR) -> dict:
    sources = []
    for spec in SOURCE_SPECS:
        path = source_dir / f"{spec['video_id']}.es.vtt"
        if not path.is_file():
            raise FileNotFoundError(f"missing caption source: {path}")
        metadata = parse_vtt(path)
        sources.append({
            **spec,
            **metadata,
            "source_file": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
            "source_url": f"https://www.youtube.com/watch?v={spec['video_id']}",
            "raw_caption_text_committed": False,
        })
    return {
        "status": "five_primary_lesson_caption_sources_recovered_and_timestamp_indexed",
        "date": "2026-12-03",
        "source_count": len(sources),
        "all_expected_sources_available": len(sources) == 5,
        "sources": sources,
        "limitations": [
            "Captions are automatic Spanish text and may misrecognize technical acronyms or chart terminology.",
            "Timestamped captions establish what the lesson says, not the correctness of a trading rule or the result of an example.",
            "No event-specific Daily Bias, external swing, protected swing, OB, Breaker, CISD anchor, POI, model or trade is adjudicated by this manifest.",
            "Raw caption text is retained in the local source cache and a separate verified ZIP archive; it is not copied into this JSON.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    manifest = build_manifest(args.source_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": manifest["status"],
        "source_count": manifest["source_count"],
        "sources": [
            {"day": s["lesson_day"], "topic": s["topic"], "cue_count": s["cue_count"],
             "duration_seconds": s["duration_seconds"], "sha256": s["sha256"]}
            for s in manifest["sources"]
        ],
        "output": str(args.output),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
