from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import csv, hashlib, html, json, re, unicodedata

ROOT = Path(__file__).resolve().parents[3]
LIB = ROOT / "Fede" / "Bootcamp_50_Lessons"
SOURCE_ZIP = ROOT.parent / "fede_caption_sources_2026-12-03_50videos.zip"
INDEX_JSON = ROOT / "reports" / "fede_extended_bootcamp_caption_audit_2026-12-03.json"
EXPECTED_ARCHIVE_SHA = "2ce712fd7cfa721d8bb26782b0bbe7132b0d8821708ddcde93b46c1423c488cb"
OUT_ZIP = LIB / "BOOTCAMP_50_LECCIONES_TRANSCRIPCIONES_2026-12-07.zip"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def slug(value):
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_")
    return value[:65] or "Leccion"

def parse_cues(raw, source_name):
    text = raw.decode("utf-8-sig", errors="replace")
    cues = []
    for block in re.split(r"\r?\n\s*\r?\n", text):
        match = re.search(
            r"(\d{2}:\d{2}:\d{2}\.\d{3})\s+-->\s+"
            r"(\d{2}:\d{2}:\d{2}\.\d{3})[^\n]*\n(.*)", block, re.S
        )
        if not match:
            continue
        start, end, body = match.groups()
        body = html.unescape(re.sub(r"<[^>]+>", " ", body))
        body = " ".join(body.split())
        if body:
            cues.append((start, end, body))
    if not cues:
        raise ValueError(f"No timestamped captions found: {source_name}")
    return cues

def main():
    LIB.mkdir(parents=True, exist_ok=True)
    vtt_dir = LIB / "01_TRANSCRIPCIONES_VTT"
    txt_dir = LIB / "02_TRANSCRIPCIONES_TXT"
    index_dir = LIB / "00_INDEX"
    for folder in (vtt_dir, txt_dir, index_dir):
        folder.mkdir(parents=True, exist_ok=True)

    archive_bytes = SOURCE_ZIP.read_bytes()
    archive_sha = sha(archive_bytes)
    if archive_sha != EXPECTED_ARCHIVE_SHA:
        raise ValueError(f"Source archive SHA mismatch: {archive_sha}")

    index = json.loads(INDEX_JSON.read_text(encoding="utf-8"))
    rows = index.get("sources", [])
    if index.get("bootcamp_total_lessons") != 50 or len(rows) != 50:
        raise ValueError("The source index does not contain exactly 50 lessons")
    if sorted(r["lesson_day"] for r in rows) != list(range(1, 51)):
        raise ValueError("The source index does not cover days 1 through 50 exactly")

    output_rows = []
    manifest_rows = []
    with ZipFile(SOURCE_ZIP, "r") as src:
        corrupt = src.testzip()
        if corrupt:
            raise ValueError(f"Source ZIP integrity error: {corrupt}")
        members = [n for n in src.namelist() if n.lower().endswith(".vtt")]
        if len(members) != 50:
            raise ValueError(f"Expected 50 VTT members, found {len(members)}")

        for row in sorted(rows, key=lambda x: x["lesson_day"]):
            day = row["lesson_day"]
            source_name = Path(row["source_file"].replace("\\", "/")).name
            matches = [n for n in members if Path(n.replace("\\", "/")).name == source_name]
            if len(matches) != 1:
                raise ValueError(f"Day {day}: source member missing or ambiguous ({source_name})")
            raw = src.read(matches[0])
            if len(raw) != row["bytes"] or sha(raw) != row["sha256"]:
                raise ValueError(f"Day {day}: source bytes/hash do not match the verified index")
            if not raw.decode("utf-8-sig", errors="replace").splitlines()[0].startswith("WEBVTT"):
                raise ValueError(f"Day {day}: invalid WebVTT header")

            cues = parse_cues(raw, source_name)
            if len(cues) != row["cue_count"]:
                raise ValueError(
                    f"Day {day}: cue count mismatch; parsed {len(cues)}, index {row['cue_count']}"
                )

            stem = f"Day_{day:02d}_{slug(row['title'])}"
            vtt_path = vtt_dir / f"{stem}.vtt"
            txt_path = txt_dir / f"{stem}.txt"
            vtt_path.write_bytes(raw)

            header = [
                f"BOOTCAMP FEDE ESSES — DAY {day:02d}",
                f"Lección: {row['title']}",
                f"Video: {row['source_url']}",
                f"Idioma: {row['caption_language']}",
                f"Tipo: {row['caption_type']}",
                f"Segmentos indexados: {row['cue_count']}",
                f"Duración (segundos): {row['duration_seconds']}",
                "Nota: subtítulos automáticos de YouTube; no verificados manualmente.",
                "",
                "TRANSCRIPCIÓN CON MARCAS DE TIEMPO",
                "",
            ]
            with txt_path.open("w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(header))
                for start, end, body in cues:
                    f.write(f"[{start} – {end}] {body}\n")

            vtt_sha = sha(vtt_path.read_bytes())
            txt_sha = sha(txt_path.read_bytes())
            output_rows.append({
                "day": day, "title": row["title"], "video_id": row["video_id"],
                "source_url": row["source_url"], "language": row["caption_language"],
                "caption_type": row["caption_type"], "cue_count": len(cues),
                "duration_seconds": row["duration_seconds"],
                "vtt_file": f"01_TRANSCRIPCIONES_VTT/{vtt_path.name}",
                "txt_file": f"02_TRANSCRIPCIONES_TXT/{txt_path.name}",
                "source_sha256": row["sha256"], "txt_sha256": txt_sha,
            })
            manifest_rows.append((vtt_path.relative_to(LIB).as_posix(), vtt_sha))
            manifest_rows.append((txt_path.relative_to(LIB).as_posix(), txt_sha))

    csv_path = index_dir / "INDICE_50_LECCIONES.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(output_rows[0].keys()))
        writer.writeheader()
        writer.writerows(output_rows)

    manifest_path = index_dir / "MANIFEST_SHA256.csv"
    with manifest_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["relative_path", "sha256"])
        writer.writerows(manifest_rows)

    total_cues = sum(r["cue_count"] for r in output_rows)
    readme = f"""# Biblioteca de transcripciones — Fede Esses Bootcamp

## Resultado de recuperación
- Lecciones: **50/50**
- Cobertura de subtítulos: **100%**
- Segmentos con timestamp indexados: **{total_cues:,}**
- Idioma recuperado: **español**
- Fuente: subtítulos automáticos de YouTube.
- Estado de revisión humana: **pendiente**. Esta biblioteca conserva las pistas de subtítulos; no implica que cada palabra o término técnico haya sido corregido contra el audio.

## Estructura
- 01_TRANSCRIPCIONES_VTT/: archivos WebVTT originales, con marcas de tiempo y estructura de subtítulos.
- 02_TRANSCRIPCIONES_TXT/: versión legible con una línea por segmento y timestamps.
- 00_INDEX/INDICE_50_LECCIONES.csv: catálogo de las 50 clases, IDs, URLs, idioma, tipo de caption, duración y archivos.
- 00_INDEX/MANIFEST_SHA256.csv: hashes para comprobar integridad.

## Procedencia e integridad
- Archivo fuente: {SOURCE_ZIP.name}
- SHA-256 fuente: {archive_sha}
- El ZIP fuente pasó testzip() sin errores.
- Los 50 archivos VTT coinciden en tamaño y SHA-256 con el índice de auditoría local.
- Cada archivo se comprobó contra el número de segmentos del índice.

## Limitaciones
Los subtítulos automáticos pueden contener errores de reconocimiento, especialmente en siglas, nombres de indicadores, conceptos de trading y texto mostrado en pantalla. Las marcas de tiempo identifican segmentos de caption, no necesariamente límites exactos de frases. Antes de promover reglas a VERIFIED, contrastar los pasajes críticos con audio/video y evidencia visual.

Esta biblioteca es un archivo de investigación personal de fuentes ya presentes en el proyecto. No sustituye la revisión metodológica de cada lección.
"""
    (index_dir / "README_BIBLIOTECA.md").write_text(readme, encoding="utf-8")

    verification = {
        "status": "PASS",
        "lessons_expected": 50,
        "lessons_archived": len(output_rows),
        "total_indexed_cues": total_cues,
        "source_archive_sha256": archive_sha,
        "source_zip_test": "PASS",
        "all_vtt_hashes_match_source_index": True,
        "all_cue_counts_match_source_index": True,
        "human_verified": False,
        "caption_type": "YouTube auto-caption",
    }
    (index_dir / "VERIFICACION_INTEGRIDAD.json").write_text(
        json.dumps(verification, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    if OUT_ZIP.exists():
        OUT_ZIP.unlink()
    with ZipFile(OUT_ZIP, "w", compression=ZIP_DEFLATED, compresslevel=9) as out:
        for folder in ("00_INDEX", "01_TRANSCRIPCIONES_VTT", "02_TRANSCRIPCIONES_TXT"):
            for path in sorted((LIB / folder).glob("*")):
                if path.is_file():
                    out.write(path, path.relative_to(LIB).as_posix())

    with ZipFile(OUT_ZIP, "r") as check:
        bad = check.testzip()
        if bad:
            raise ValueError(f"Final ZIP integrity error: {bad}")
        names = check.namelist()
        vtt_count = sum(n.endswith(".vtt") for n in names)
        txt_count = sum(n.endswith(".txt") for n in names)
        if vtt_count != 50 or txt_count != 50:
            raise ValueError(f"Final ZIP missing files: VTT={vtt_count}, TXT={txt_count}")

    print(json.dumps({
        **verification,
        "final_zip": str(OUT_ZIP),
        "zip_sha256": sha(OUT_ZIP.read_bytes()),
        "zip_size_bytes": OUT_ZIP.stat().st_size,
        "zip_entries": len(names),
        "vtt_files": vtt_count,
        "txt_files": txt_count,
        "index_csv": str(csv_path),
        "readme": str(index_dir / "README_BIBLIOTECA.md"),
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
