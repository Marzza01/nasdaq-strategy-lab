# Biblioteca de transcripciones — Fede Esses Bootcamp

## Resultado de recuperación
- Lecciones: **50/50**
- Cobertura de subtítulos: **100%**
- Segmentos con timestamp indexados: **65,814**
- Idioma recuperado: **español**
- Fuente: subtítulos automáticos de YouTube.
- Estado de revisión humana: **pendiente**. Esta biblioteca conserva las pistas de subtítulos; no implica que cada palabra o término técnico haya sido corregido contra el audio.

## Estructura
- 01_TRANSCRIPCIONES_VTT/: archivos WebVTT originales, con marcas de tiempo y estructura de subtítulos.
- 02_TRANSCRIPCIONES_TXT/: versión legible con una línea por segmento y timestamps.
- 00_INDEX/INDICE_50_LECCIONES.csv: catálogo de las 50 clases, IDs, URLs, idioma, tipo de caption, duración y archivos.
- 00_INDEX/MANIFEST_SHA256.csv: hashes para comprobar integridad.

## Procedencia e integridad
- Archivo fuente: fede_caption_sources_2026-12-03_50videos.zip
- SHA-256 fuente: 2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb
- El ZIP fuente pasó testzip() sin errores.
- Los 50 archivos VTT coinciden en tamaño y SHA-256 con el índice de auditoría local.
- Cada archivo se comprobó contra el número de segmentos del índice.

## Limitaciones
Los subtítulos automáticos pueden contener errores de reconocimiento, especialmente en siglas, nombres de indicadores, conceptos de trading y texto mostrado en pantalla. Las marcas de tiempo identifican segmentos de caption, no necesariamente límites exactos de frases. Antes de promover reglas a VERIFIED, contrastar los pasajes críticos con audio/video y evidencia visual.

Esta biblioteca es un archivo de investigación personal de fuentes ya presentes en el proyecto. No sustituye la revisión metodológica de cada lección.
