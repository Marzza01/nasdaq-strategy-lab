
import argparse, json, os, re, subprocess, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT = ROOT / "reports" / "fede_serial_execution_checkpoint_2026-12-04.json"
VALID_TASKS = {f"F{i:02d}" for i in range(1, 11)}
VALID_STATUSES = {"in_progress", "blocked", "complete"}

def atomic_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_name, path)
    except Exception:
        try: os.unlink(tmp_name)
        except OSError: pass
        raise

def load(path):
    if not path.exists():
        return {"version": 1, "mode": "single_trader_serial", "selected_trader": "Fede", "history": []}
    return json.loads(path.read_text(encoding="utf-8"))

def save(path, task, stage, status, note, artifacts, commit):
    if task not in VALID_TASKS:
        raise ValueError(f"Task must be one of {sorted(VALID_TASKS)}")
    if status not in VALID_STATUSES:
        raise ValueError(f"Status must be one of {sorted(VALID_STATUSES)}")
    data = load(path)
    stamp = datetime.now(timezone.utc).isoformat()
    event = {
        "timestamp_utc": stamp, "task_id": task, "stage": stage,
        "status": status, "note": note, "artifacts": artifacts,
        "commit": commit or None
    }
    data.update({
        "version": 1, "mode": "single_trader_serial",
        "selected_trader": "Fede", "active_task_id": task,
        "stage": stage, "status": status, "note": note,
        "artifacts": artifacts, "last_commit": commit or data.get("last_commit"),
        "last_updated_utc": stamp
    })
    history = data.setdefault("history", [])
    history.append(event)
    data["history"] = history[-200:]
    atomic_json(path, data)
    return data

def main():
    ap = argparse.ArgumentParser(description="Durable, atomic checkpoints for serial Fede methodology work.")
    ap.add_argument("action", choices=("show", "save"))
    ap.add_argument("--task", default="F01")
    ap.add_argument("--stage", default="")
    ap.add_argument("--status", choices=sorted(VALID_STATUSES), default="in_progress")
    ap.add_argument("--note", default="")
    ap.add_argument("--artifact", action="append", default=[])
    ap.add_argument("--commit", default="")
    ap.add_argument("--path", type=Path, default=DEFAULT)
    args = ap.parse_args()
    if args.action == "show":
        print(json.dumps(load(args.path), ensure_ascii=False, indent=2))
        return 0
    if not args.stage.strip() or not args.note.strip():
        ap.error("save requires non-empty --stage and --note")
    result = save(args.path, args.task, args.stage, args.status, args.note, args.artifact, args.commit)
    print(json.dumps({
        "saved": True, "path": str(args.path), "active_task_id": result["active_task_id"],
        "stage": result["stage"], "status": result["status"],
        "history_entries": len(result["history"]), "last_commit": result.get("last_commit")
    }, ensure_ascii=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

