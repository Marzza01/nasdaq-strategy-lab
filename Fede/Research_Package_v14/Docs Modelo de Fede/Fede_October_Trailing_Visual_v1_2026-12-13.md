# October trailing source visual review - section 491

Source: https://www.youtube.com/watch?v=f95Gt3-iIvo&t=1574s. Existing local 36-second video-only clip and six original frames inspected. Relative offsets are not independently authenticated absolute source timestamps.

| Observation | Frames 4/10/16 | Frames 22/28/34 |
|---|---:|---:|
| Replay position quantity | 30 | 40 |
| Displayed average | 31139.00 | 31141.00 |
| Stop | 31074.00 | 31094.50 |
| Target | 31224.50 | 31224.50 |
| Risk ticks displayed | 260 | 186 |
| Reward ticks displayed | 342 | 335 |

Frame10 shows Oct2 2026 chart cursor date; frame16 shows quantity menu; frame22 shows buy10 replay notification. The support rectangle and upper horizontal mark remain visible. Sampled latest candle highs do not reach the upper mark. Do not identify the mark as the structural break required by the caption without resolving the exact referenced structure. The post-change reward label differs by one tick from rounded displayed prices; preserve both rather than infer precise fills. No actual trade authenticated.

Next: compare the identified Oct2 replay window with existing authorized minute data, accounting for contract/clock differences, before attempting a point-level reconciliation. If not supported, retain the source ambiguity rather than treating the visual mark as a mandatory gate.

## Checkpoint record

Section491: recovered local clip f95Gt3-iIvo requested 1574-1610s, video-only, six manually inspected original frame images at relative offsets 4/10/16/22/28/34s. TradingView replay MNQZ2026 1m, frame10 cursor date Oct2 2026 (not publication Oct28), timezone unverified. Before/after UI: 30/40 contracts, displayed average 31139/31141, stop 31074/31094.50, target unchanged 31224.50; buy10 notification at frame22. Stop tightens 82 ticks, risk label 260/186 ticks, remains below displayed average; displayed reward label 342/335 vs rounded-label arithmetic 342/334. No exact weighted fill or actual risk reconciliation. Latest visible candles remain below marked upper black line in sampled images, including after stop change. Therefore cannot identify that line as required break reference or bind protected low/stop buffer. Support rectangle visible, exact POI not certified. Clip/frame/log hashes pinned, raw assets ignored; no independent audio. Six focused tests passed (3 new,3 regression). No source case selection or management engine change; G1/G2 open; V1/V2 unchanged; Fabio paused.
