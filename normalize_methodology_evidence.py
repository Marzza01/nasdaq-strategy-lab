"""Move tracker annotations out of file references, preserving source notes."""
import argparse
import json
import re
from pathlib import Path


def normalize(text, root):
    """Return updated tracker text; reject genuinely unresolved file references."""
    data = json.loads(text)
    eol = "\r\n" if "\r\n" in text else "\n"

    def array(items):
        return json.dumps(items, ensure_ascii=False, indent=2).replace(
            "\n", eol + "      "
        )

    for task in data["tasks"]:
        evidence = task["evidence"]
        notes = list(task.get("evidence_notes", ()))
        keep = []
        changed = False
        for entry in evidence:
            if (root / entry).is_file():
                if entry not in keep:
                    keep.append(entry)
                continue
            lead = re.split(r" [-?\u2014] ", entry, maxsplit=1)[0]
            paths = []
            for segment in lead.split("; "):
                if (root / segment).is_file():
                    paths.append(segment)
                elif re.fullmatch(r"[\w./-]+\.(?:md|py|json|csv|html)", segment):
                    raise ValueError(f'{task["id"]}: missing evidence file {segment}')
                else:
                    break
            if not paths:
                raise ValueError(f'{task["id"]}: no file reference in {entry}')
            keep.extend(path for path in paths if path not in keep)
            if entry not in notes:
                notes.append(entry)
            changed = True
        if not changed:
            continue

        task_start = text.index('"id": "' + task["id"] + '"')
        start = text.index('"evidence": ', task_start) + len('"evidence": ')
        parsed, length = json.JSONDecoder().raw_decode(text[start:])
        assert parsed == evidence
        formatted = array(keep)
        text = text[:start] + formatted + text[start + length:]
        if "evidence_notes" in task:
            pos = text.index('"evidence_notes": ', task_start) + len('"evidence_notes": ')
            _, length = json.JSONDecoder().raw_decode(text[pos:])
            text = text[:pos] + array(notes) + text[pos + length:]
        else:
            pos = start + len(formatted)
            text = text[:pos] + "," + eol + '      "evidence_notes": ' + array(notes) + text[pos:]
    return text


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="apply verified edits")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    path = root / "reports/methodology_task_tracker_2026-12-03.json"
    original = path.read_bytes().decode("utf-8")
    revised = normalize(original, root)
    if original != revised:
        if not args.write:
            parser.exit(1, "Tracker needs normalization; use --write.\n")
        path.write_bytes(revised.encode("utf-8"))


if __name__ == "__main__":
    main()
