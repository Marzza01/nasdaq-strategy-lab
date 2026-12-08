# Fede caption archive reconciliation ? 2026-12-07

## Bootcamp 50 lessons

The official 50-video source archive contains exactly the 50 YouTube video IDs in the Bootcamp index. All 50 raw VTT files are byte-identical to the organized VTT files, and their SHA-256 values match the index. The organized library has 50 VTT, 50 timestamped TXT and 65,814 indexed cues.

The final organized ZIP is versioned in this private repository at Fede/Bootcamp_50_Lessons/BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip. The extracted VTT/TXT folders remain local on D: and are ignored by Git. The original 50-video source ZIP remains local; its SHA-256 is recorded in the manifest and Bootcamp index.

## Earlier and expanded caption archives

- fede_caption_sources_2026-12-03_32videos.zip: 32 VTT; 31 correspond to Bootcamp lessons and one is the separate definitive-2026 strategy video IzV6U0RjU7k. It also contains two metadata/audit JSON files preserved under historical_metadata_snapshots_2026-12-03/.
- nasdaq-strategy-lab-source-captions-2026-12-03.zip: five VTT, all exact byte-identical members of the 50-video Bootcamp source archive.
- nasdaq-strategy-lab-source-captions-2026-12-03-expanded.zip: ten VTT; nine are Bootcamp lessons and one is the separate definitive-2026 strategy video. All ten match corresponding source bytes in the 50-video or 32-video archive.

## Separate definitive 2026 source

Video ID: IzV6U0RjU7k
URL: https://www.youtube.com/watch?v=IzV6U0RjU7k
Channel: Fede Esses
Published: 2026-08-27
Language/type: Spanish auto-generated captions; not human-verified
Metadata: data/source_transcripts/fede_ultimate_2026_es_auto_metadata.json
Local VTT: reports/_source_caption_temp/primary_sources/IzV6U0RjU7k.es.vtt
Local VTT bytes: 252,562
Local VTT SHA-256: d5257e3c722ceaccc7e99e96bec068e81de9c5af5a0a6cb6ee056f2e974c056e

The raw VTT remains local because the existing source record explicitly says full transcript text is intentionally not retained in the repository. The source metadata, timestamped audit findings and archive reconciliation are versioned. Do not promote ASR wording to a verified trading rule without audio/visual review.

## Evidence quality boundary

These are YouTube auto-captions, not human-verified transcripts. The 50/50 availability gate is satisfied; methodological review, terminology correction, source adjudication and implementation validation remain separate work.

## Historical 27-video IFVG playlist recovery ? 2026-12-08

The legacy research archive contained a separate original ZIP for the playlist Estrategia IFVG - ICT x SMC (27 entries). It was recovered without merging historical code into the active model. All 27 es-orig VTT tracks are now versioned in Fede/Source_Library/IFVG_Playlist_2024/; the original ZIP, JSON manifest and a per-video CSV are preserved alongside them. The source manifest reports 27/27 captioned videos and zero missing tracks; each extracted VTT passed byte-length and SHA-256 verification.

These are historical source captions, not human-verified transcripts and not automatically applicable to the definitive 2026 model. The 27-video source-availability audit can now proceed from a complete, versioned local corpus.
