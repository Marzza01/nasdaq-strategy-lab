# Fede Esses - Daily Bias and Higher-Timeframe Context review

Date: 2026-12-04

**Status: 2024/2025 Daily Bias rules are documented historically. The reviewed definitive 2026 primary video does not mention Daily Bias or previous-day high/low in its captions; it instead explicitly uses 1H/4H/15m trend alignment. Do not import the old Daily Bias formula into the 2026 model without event-level confirmation.**

## Primary sources

### 2024 strategy video
- Video ID: \`rg6Pk9doyAU\`
- Upload date: 2023-12-27
- Duration: 24:21
- Track: \`es-orig\`
- VTT cue timestamps: 1,287
- SHA-256: \`4c4e64d89a568092bc5f5085a4b2bb392666a063130b44b4618b16d0ad8e27ed\`

### 2025 four-step checklist
- Title: The Checklist That Will Make Me Rich
- Video ID: \`1lyqcNHUeo8\`
- Upload date: 2025-07-12
- Duration: 23:43
- Track: \`es-orig\`
- VTT cue timestamps: 1,414
- SHA-256: \`0fcf02f451be7cd2355daedc99e997bd0c51dcad73082025cfeedb9ecab2dee9\`

### Bootcamp Day 35 — Complicating Things
- Video ID: \`RkV4Op4S3CA\`
- Duration: 07:38.36
- Track: Spanish YouTube auto-captions (\`es\`)
- Caption cues: 486
- SHA-256: \`39aeddbec236bd3d7b8f92ecf4f39bce6bc3a1542946a2963d982190c7b18e12\`

### Definitive 2026 strategy video
- Video ID: \`IzV6U0RjU7k\`
- Published: 2026-08-27
- Duration: 22:27.84
- Track: Spanish YouTube auto-captions
- Caption cues: 1,426
- SHA-256: \`d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e\`
- Existing visual review: \`FEDE_DEFINITIVE_2026_VISUAL_REVIEW_2026-12-03.md\`

## Historical Daily Bias rules

### 2024 strategy
The 2024 strategy video describes a previous-day candle-close directional filter, alongside higher-timeframe discount/POI, liquidity sweep and the 09:30–11:00 ET example window. This is a historical 2024 rule set, not automatically the current 2026 calculation.

### 2025 four-step checklist
The 2025 checklist makes the historical calculation more explicit:
- A Daily candle close above the previous day's high supports a bullish PDCC component.
- A Daily candle close below the previous day's low supports a bearish PDCC component.
- Day47 shows a prior Daily candle close above a reference high while Daily structure remains bearish; Fede says to follow structure. PDCC alone is therefore not the complete Daily Bias decision.
- The July 2025 cross-source review explicitly says PDCC and 4H trend/liquidity methods can act in conjunction. The exact 4H causal-swing selector and precedence when readings disagree remain unresolved.
- The 09:30–11:00 ET window is an example, not a universal restriction; Fede says the model can be used in London, Asia or New York.

### Day 35 — simplified workflow
Day 35 lists Daily Bias among the tools Fede had been using, but does not calculate it. It emphasizes:
- simplify rather than stacking every concept;
- align with the 4H, 1H and 15m trend;
- combine a relevant liquidity take with a POI reaction;
- use a lower-timeframe confirmation such as BOS, IFVG, CISD or SMT as context, not all at once.

This supports the historical role of directional context, not a deterministic Daily Bias formula.

## Definitive 2026 source comparison

The 2026 primary video's Spanish caption track has no occurrence of the terms \`Daily Bias\`, \`bias\`, \`previous day\`, \`yesterday\`, \`PDH\`, \`PDL\`, \`daily candle\` or \`vela diaria\`.

Instead, the speaker explicitly says to align with the trend of **1H, 4H and 15m** (13:48–13:55; reiterated around 16:18–16:25). The 2026 video presents three opening-session variables/models and says Models 1 and 2 should be in the direction of trend. It does not state that the 2024/2025 previous-day-high/low calculation remains a required filter.

The 2026 video also offers two example operating windows, 08:00–09:30 ET and 09:30–11:00 ET (around 08:28–08:45). Those are session choices, not a Daily Bias calculation.

Caption absence is not proof that Fede never uses Daily Bias elsewhere. It does mean this definitive 2026 strategy source does not authorize importing the old PDH/PDL formula as a current mandatory rule.

## Version boundary

| Version | Source-supported context | Calculation status |
|---|---|---|
| 2024 | Previous-day candle-close directional filter; HTF discount/POI and liquidity | Historical rule |
| 2025 checklist + Day47 | PDCC component vs PDH/PDL; Daily structure and 4H trend/liquidity can act in conjunction; 1H/15m refine | Historical components stated; complete classifier, 4H swing selection and precedence remain manual |
| 2025 Day35 | Daily Bias named; 4H/1H/15m trend alignment and liquidity+POI reaction emphasized | Calculation not defined |
| Definitive 2026 | 1H/4H/15m trend alignment explicitly stated; no Daily Bias/PDH/PDL wording in captions | Current Daily Bias calculation not established |

## Unresolved for the definitive 2026 model

1. Whether Daily Bias is a separate required variable in the 2026 strategy.
2. Whether 2026 still uses the 2025 Daily close vs previous-day high/low formula.
3. Whether 4H structure/liquidity can override or only confirm Daily direction.
4. Whether 1H/4H/15m trend alignment replaces Daily Bias or is a separate filter.
5. Whether Model 3 retracement can be counter-directional in defined circumstances or only in the shown example.
6. Whether the session windows are hard limits, preferred windows or merely examples.

## Implementation decision

- Keep the 2024/2025 Daily Bias formula version-scoped.
- The historical 2025 calculator implements the PDCC component only, not the complete Daily Bias; its coarse 4H context input is manual and does not implement the 4H trend/liquidity/swing method.
- Treat the two 2025 methods as potentially conjunctive; do not invent a precedence rule or automated 4H swing selector.
- For the definitive 2026 model, record 1H/4H/15m trend alignment as directly caption-supported; do not hard-code PDH/PDL as a mandatory Daily Bias filter yet.
- Resolve the 2026 rule against the six-event chart sample and any additional original audio/chart evidence.
- Do not generate trades or activate a bias detector from this historical rule alone.

No trade signals, backtest trades or live orders were created.
