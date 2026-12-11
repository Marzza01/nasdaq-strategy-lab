"""Optional local content-addressed review export; no provider authentication."""
import json,os,tempfile
from hashlib import sha256
from pathlib import Path
from fede_live_observer_store import canonical

ROOT=Path(__file__).resolve().parent

def validate_directory(folder,*,db,spool,permission,history):
    p=Path(folder).resolve(strict=True)
    if not p.is_dir():raise ValueError("Existing review directory required")
    for other in (ROOT,Path(spool).resolve()):
        if p==other or p in other.parents or other in p.parents:
            raise ValueError("Review directory must be separate from repository and spool")
    for other in (db,permission,history):
        q=Path(other).resolve()
        if p==q or p in q.parents or q in p.parents:
            raise ValueError("Review directory must be separate from capture files")
    return p

def publish(folder,reviews):
    """Write exact canonical review list once, publish by hard link without overwrite."""
    if not isinstance(reviews,list):raise ValueError("Review list required")
    raw=canonical(reviews).encode("utf-8")
    h=sha256(raw).hexdigest()
    result=dict(m1_reviews_sha256=h,m1_review_file=None,m1_review_file_bytes=0)
    if not reviews:return result
    folder=Path(folder)
    target=folder/(h+".json")
    def verify():
        if target.is_symlink() or not target.is_file() or target.read_bytes()!=raw:
            raise ValueError("Existing review file conflicts with digest")
    if target.exists() or target.is_symlink():verify()
    else:
        fd,name=tempfile.mkstemp(prefix=".review-",suffix=".tmp",dir=folder)
        try:
            with os.fdopen(fd,"wb") as f:
                f.write(raw);f.flush();os.fsync(f.fileno())
            try:os.link(name,target)
            except FileExistsError:verify()
        finally:
            Path(name).unlink()
    result.update(m1_review_file=target.name,m1_review_file_bytes=len(raw))
    return result
