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
        "source_key": "day18_order_blocks",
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
        "source_key": "day22_daily_bias",
        "lesson_day": 22,
        "topic": "Daily Bias",
        "video_id": "pF3-VLd0Tgg",
        "key_timestamps": ["00:10:21", "00:11:10", "00:12:46", "00:13:03",
                           "00:14:45", "00:15:40", "00:16:36", "00:16:48",
                           "00:27:15", "00:27:29", "00:28:00", "00:29:05",
                           "00:29:25", "00:30:36", "00:31:05", "00:31:36",
                           "00:32:07"],
        "findings": [
            "The lesson uses the prior daily candle high/low as PDH/PDL liquidity references.",
            "PDCC is the close of the prior daily candle; the explanation compares that close and displacement with prior-day extremes and relevant swings.",
            "The premarket question is which relevant liquidity side is more plausible, followed by waiting for market behavior and lower-timeframe confirmation.",
            "Daily internal liquidity is described as a daily FVG; external liquidity as relevant daily highs/lows.",
            "In a separate 4H worked example, the presenter calls the relevant 4H low external liquidity and the price action inside the last relevant high/low internal; he says a countertrend buy needs a relevant 1H/4H or 15m structure break from an important zone.",
            "The presenter says not to predict a countertrend reversal; until relevant structure changes, he prefers to join the direction the price has already demonstrated.",
            "The lesson marks PDCC, PDH, PDL, relevant liquidity and structure, then scales timeframes to refine the same directional read.",
        ],
        "limitations": [
            "PDCC is not a standalone binary Daily Bias rule.",
            "The 4H external/internal description is tied to that chart example; reconcile it with Day 32's explicitly Daily-scoped definitions rather than forcing one universal timeframe label.",
            "Exact swing, zone and structure-break levels remain visually dependent.",
            "The six event-specific Daily Bias labels remain manual and unadjudicated.",
        ],
    },
    {
        "source_key": "day26_smt_protected_swings",
        "lesson_day": 26,
        "topic": "SMT y Protected High/Low",
        "video_id": "l568b_-taTY",
        "key_timestamps": ["00:04:06", "00:04:23", "00:05:02", "00:09:00",
                           "00:15:31", "00:15:50", "00:16:24", "00:17:18",
                           "00:17:28", "00:17:42", "00:17:57"],
        "findings": [
            "SMT is a divergence between correlated instruments when one takes a high/low that the other does not; NQ and ES are the principal futures example.",
            "The presenter treats SMT as an additional confluence, not a standalone entry signal.",
            "In the illustrated bearish case, higher-timeframe direction, a lower-timeframe SMT, a structure break down and reaction to another FVG support treating the relevant high as protected; the stop belongs beyond that high.",
            "The SMT/protected reference is relevant only through the intended move; once the target low is reached, the SMT is no longer kept active.",
            "The presenter advises looking for SMT in the higher-timeframe direction and not forcing countertrend SMT.",
            "A separate failed-BOS/protected-high concept from another mentor is mentioned as something studied but not used by the presenter.",
        ],
        "limitations": [
            "The protected-swing sequence is illustrated, not provided as a deterministic swing-selection algorithm.",
            "The failed-BOS concept is explicitly not adopted by the presenter and must not be implemented as his rule.",
            "Protected High/Low labels remain pending visual adjudication for the six events.",
        ],
    },
    {
        "source_key": "day28_ifvg",
        "lesson_day": 28,
        "topic": "IFVG",
        "video_id": "NTnjdu_rwWI",
        "key_timestamps": ["00:01:40", "00:02:44", "00:03:53", "00:06:38",
                           "00:07:19", "00:07:41", "00:08:28", "00:09:36",
                           "00:11:13", "00:12:06", "00:13:53", "00:14:59"],
        "findings": [
            "A FVG is the three-candle imbalance between the first and third candle.",
            "An inverse FVG is created when a candle body closes beyond the relevant FVG boundary; a wick alone does not invalidate the zone.",
            "A respected FVG can be wicked into without being invalidated if the body does not close beyond the boundary.",
            "The path to the intended liquidity should contain one clear FVG; if multiple gaps remain, change timeframe, and if clarity is still absent do not force the setup.",
            "The IFVG must be visually clear and supported by the wider timeframe context, liquidity and target.",
        ],
        "limitations": [
            "The exact timeframe-switch direction is contextual; the source demonstrates checking different frames rather than a fixed algorithm.",
            "Geometric counts do not determine which FVG is visually clear or relevant.",
        ],
    },
    {
        "source_key": "day32_internal_external_structure",
        "lesson_day": 32,
        "topic": "Estructura interna y externa",
        "video_id": "f6s15gIdifA",
        "key_timestamps": ["00:00:30", "00:00:48", "00:00:54", "00:01:43",
                           "00:02:11", "00:02:24", "00:03:21", "00:04:00",
                           "00:06:12", "00:06:40", "00:07:44", "00:08:11",
                           "00:09:36", "00:10:21", "00:11:19", "00:11:30",
                           "00:13:15", "00:13:53", "00:14:30", "00:14:50",
                           "00:15:12", "00:18:55", "00:19:08", "00:19:20",
                           "00:20:02", "00:20:21", "00:21:06", "00:22:06"],
        "findings": [
            "In the lesson's explicit Daily-timeframe framing, internal liquidity is a three-candle FVG.",
            "External liquidity is a relevant daily swing high or swing low.",
            "The examples describe movement from external liquidity to internal liquidity and then toward another external level.",
            "When the presenter scales down from Daily, he describes additional 4H/1H structure and liquidity areas inside the Daily framework; this does not promote every lower-timeframe pivot to Daily external liquidity.",
            "In examples, a candle close beyond a relevant swing high/low is described as a structure break; the lesson does not supply a mechanical swing-selection or pivot-width rule.",
            "The presenter also discusses using NQ/ES SMT as a confluence around external-liquidity events.",
        ],
        "limitations": [
            "The lesson does not provide a deterministic rule for selecting the relevant external swing.",
            "The Daily definitions must not be mechanically projected onto every lower timeframe without preserving the hierarchy.",
            "Captioned examples do not expose exact chart boundaries or all selected swing labels; the visual selection remains pending.",
        ],
    },
    {
        "source_key": "day34_cisd",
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
        "source_key": "day37_no_trade",
        "lesson_day": 37,
        "topic": "Cuándo no operar",
        "video_id": "nc1xNRpbQqk",
        "key_timestamps": ["00:02:24", "00:02:33", "00:03:04", "00:04:03",
                           "00:06:35", "00:07:04", "00:11:39", "00:12:04",
                           "00:13:20", "00:14:33", "00:15:18", "00:26:53",
                           "00:27:04", "00:28:02"],
        "findings": [
            "If no entry appears in the intended higher-timeframe direction, leave the charts rather than force a countertrend trade from FOMO.",
            "If higher-timeframe structure is unclear or split across 4H/1H/15m, do not drill down to lower timeframes merely to manufacture an entry.",
            "Lateral/accumulation conditions are described as poor trading environments; clearer directional structure with liquidity and POI reaction is preferred.",
            "The lesson distinguishes trading the directional impulse from trying to trade the pullback into the POI.",
            "The presenter warns against demanding a target or continuation where the higher-timeframe context does not provide clarity.",
        ],
        "limitations": [
            "Bootcamp-era no-trade examples; current 2026 model rules take precedence where they differ.",
            "The lesson does not provide a fully numeric sideways-market or split-bias threshold.",
        ],
    },
    {
        "source_key": "day38_strategy_setup",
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
            "The speaker calls this an eight-step breakdown although the sequence spoken contains additional elements; preserve the sequence without imposing a rigid count.",
            "Breaker is named as a possible POI category, but the lesson does not define a complete formation/invalidation/retest lifecycle.",
        ],
        "limitations": [
            "This is Bootcamp-era material; the definitive 2026 strategy takes precedence where schedule, risk or model rules differ.",
            "The visual clarity of the single FVG and the relevant POI remain manual decisions.",
        ],
    },
    {
        "source_key": "day47_top_down",
        "lesson_day": 47,
        "topic": "Top-down analysis",
        "video_id": "IBQs-wdBQ6g",
        "key_timestamps": ["00:00:34", "00:01:18", "00:02:11", "00:03:08",
                           "00:03:22", "00:04:12", "00:06:21", "00:08:19",
                           "00:09:23", "00:10:14", "00:11:37", "00:12:04",
                           "00:20:19", "00:21:19", "00:26:12"],
        "findings": [
            "The top-down sequence is weekly, daily, 4H, 1H, 15m, 5m and 1m.",
            "The central idea is to unify higher-timeframe context, relevant liquidity sweep and reaction to a point of interest, then execute on lower timeframes.",
            "The presenter describes external-liquidity targets and checks the number of FVG obstacles between entry and target.",
            "IFVG, CISD, FVG respect/retest and SMT are discussed as possible confirmations; the lesson explicitly says no single one is obligatory in every trade.",
            "SMT at a relevant external swing is more meaningful than forcing a divergence at an arbitrary internal swing; higher-timeframe direction remains important.",
            "When higher and medium timeframes lack clarity or are accumulating, lower-timeframe execution becomes riskier and should not be forced.",
        ],
        "limitations": [
            "Bootcamp-era execution alternatives; the definitive 2026 strategy's core three-step model takes precedence.",
            "The source does not provide a deterministic algorithm for selecting every external swing or ranking all POIs.",
        ],
    },
    {
        "source_key": "definitive_2026_strategy",
        "lesson_day": None,
        "source_version": "definitive_2026",
        "topic": "Estrategia definitiva 2026",
        "video_id": "IzV6U0RjU7k",
        "key_timestamps": ["00:07:19", "00:07:47", "00:08:30", "00:09:56",
                           "00:10:03", "00:10:34", "00:11:42", "00:12:13",
                           "00:12:54", "00:13:37", "00:14:04", "00:14:28",
                           "00:14:44", "00:15:01", "00:15:31", "00:15:39",
                           "00:17:42", "00:18:11", "00:20:02", "00:20:11", "00:20:21"],
        "findings": [
            "The definitive 2026 video identifies two operating windows in New York time: Asia 08:00-09:30 and New York AM 09:30-11:00; prepare 15 minutes before and close charts when the window ends.",
            "The core strategy is summarized as three elements: liquidity manipulation/sweep, IFVG and a clear objective.",
            "Model 1 is the opening manipulation scenario; Model 2 is continuation after opening expansion and a pullback; Model 3 is a later retracement scenario.",
            "Model 3 is the fallback retracement when neither the opening-manipulation scenario nor the expansion/continuation scenario has produced an entry; Fabio explains it as a possible return toward an area that can rebalance buyer/seller positioning.",
            "In the Model 3 example, price takes a prior low but fails to close below it, then closes above the relevant high; the speaker calls this a failed displacement/liquidity sweep rather than a confirmed bearish break.",
            "The FVG is explained as a three-candle gap where the first and third candle wicks do not overlap. If price invalidates the FVG instead of respecting it, the resulting IFVG is used as the entry trigger; unfilled FVG/POI areas are the objectives.",
            "The visual chart example appears to be a long retracement against the broader bearish context stated by the speaker. This confirms that one Model 3 example is counter-directional, not that every Model 3 must be countertrend.",
            "Once one variable produces a trade, the speaker says to leave after either TP or SL rather than keep searching for another variable in that session; if the day's conditions are poor, do not trade.",
            "For the continuation example, he describes moving the stop to break-even when price reaches the first intermediate swing that is not the final target; this is a described practice, not a fully specified universal algorithm.",
            "The visual plan slide confirms 0.5%-0.7% risk per trade, one trade per day by default, one TP and exit or one SL and exit; if both sessions are traded, take one trade in each session.",
            "The video emphasizes adherence to a trading plan, risk management and psychology; its performance claims are not validation evidence.",
        ],
        "limitations": [
            "The Model 3 chart example and plan slide were visually reviewed, but the full six-event gallery is not adjudicated; the example is not a universal countertrend rule.",
            "At 19:49 the auto-caption appears to say approximately 1:1.3, while the 19:45 chart measurement displays 2.55R (37-point stop / 94.25-point target). Treat the R:R of this example as unresolved until original audio and frame timing are reconciled.",
            "The exact stop/target selection for Model 3 and the mechanical trigger for the break-even move are not fully specified.",
            "The three models are not event-adjudicated, and their implementation must remain separate.",
            "No profitability or live-trading conclusion is inferred from the presenter's reported results.",
        ],
        "visual_review": {
            "status": "partial_primary_video_frame_review",
            "video_file": "reports/_source_video_temp/definitive_2026_strategy.f137.mp4",
            "video_file_sha256": "b3abc7416f27123e24a1b1023e8521d10fc3d032e4105badee6d306dd6880465",
            "video_format": "1080p video-only stream (format 137); audio not included in this local copy",
            "frames": [
                {"timestamp":"00:09:56","path":"reports/_source_video_temp/frames/000956_chart.jpg","sha256":"742d95e836cd5e8d31729bb72f37b51f1b44df1dc829ff21f38b1b9a17894e43","observation":"The slide explicitly labels Model 2 as continuation and illustrates an FVG point of interest / lower-timeframe IFVG workflow."},
                {"timestamp":"00:14:04-00:15:39","path":"reports/_source_video_temp/frames/001404_chart.jpg; 001501_chart.jpg; 001531_chart.jpg","sha256":"c7f52ca446ec7ca86dabd432acb1660af565c8d3d8d818b7b6fe0e69e7ba6707; 4132978cb48845785cc6eb4ae9ff0a0ff8d44b2e2616e615425c6435384d2f02; aeb9329e74bb92211c3fb0e29b5451a9c1765c174aa601edda07cd19d3007c44","observation":"Chart sequence is consistent with the spoken Model 3 example: low sweep / POI reaction / IFVG and a retracement setup; exact candle/zone boundaries still need full-frame adjudication."},
                {"timestamp":"00:19:45","path":"reports/_source_video_temp/frames/001945_chart.jpg","sha256":"ed697e9e2f597e26584453ebbe16dafa45fea7a9f9109f102590f4ea9583a7aa","observation":"A 1m NQ chart risk tool displays a 37-point stop, 94.25-point target and 2.55 risk/reward ratio in this example."},
                {"timestamp":"00:20:11","path":"reports/_source_video_temp/frames/002011.jpg","sha256":"8748b33952b6fd63e43c6dda56c103588fbb64454fadd36ee443fb2d71450ba4","observation":"The plan slide visually states 0.5%-0.7% per trade, one trade per day, one TP then leave, one SL then leave, and one trade per session if both sessions are traded."}
            ],
            "audio_review_status": "auto-caption transcript reviewed; original audio not manually transcribed",
            "six_event_gallery_status": "still_pending"
        }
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
        "status": "ten_primary_lesson_caption_sources_recovered_and_timestamp_indexed",
        "date": "2026-12-03",
        "source_count": len(sources),
        "all_expected_sources_available": len(sources) == len(SOURCE_SPECS) == 10,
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
            {"key": s["source_key"], "day": s["lesson_day"], "topic": s["topic"],
             "cue_count": s["cue_count"], "duration_seconds": s["duration_seconds"],
             "sha256": s["sha256"]}
            for s in manifest["sources"]
        ],
        "output": str(args.output),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
