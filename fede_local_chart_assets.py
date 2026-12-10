"""Private PNG chart copies; explicit origin scope, not authentication."""
import re,struct,zlib
from hashlib import sha256
from pathlib import Path
from fede_day33_opportunity_review import ORIGINS
from fede_2026_asia_pm_candidates import ROOT

SCOPES=("supplied_journal",*ORIGINS)
DEFAULT_ROOT=ROOT/"data/local/fede_chart_assets"
MAX_BYTES=16*1024*1024
MAX_SIDE=4096
SIGNATURE=bytes.fromhex("89504e470d0a1a0a")
REF=re.compile(r"local-chart:([a-z_]+):([0-9a-f]{64})",re.ASCII)

def scope_check(scope):
    if scope not in SCOPES:raise ValueError("Explicit chart scope required")

def png_info(data):
    """Bounded PNG chunk/header checks, not full pixel decoding."""
    if not isinstance(data,bytes) or len(data)>MAX_BYTES or not data.startswith(SIGNATURE):
        raise ValueError("PNG signature or size invalid")
    i=8;size=None;idat=False
    while i<len(data):
        if i+12>len(data):raise ValueError("Truncated PNG chunk")
        n=struct.unpack_from(">I",data,i)[0];end=i+12+n
        if end>len(data):raise ValueError("Truncated PNG payload")
        typ=data[i+4:i+8];payload=data[i+8:i+8+n]
        if zlib.crc32(typ+payload)&0xffffffff!=struct.unpack_from(">I",data,i+8+n)[0]:
            raise ValueError("PNG CRC mismatch")
        if size is None:
            if typ!=b"IHDR" or n!=13:raise ValueError("PNG IHDR required")
            w,h,depth,color,comp,flt,interlace=struct.unpack(">IIBBBBB",payload)
            allowed={0:{1,2,4,8,16},2:{8,16},3:{1,2,4,8},4:{8,16},6:{8,16}}
            if not (1<=w<=MAX_SIDE and 1<=h<=MAX_SIDE) or depth not in allowed.get(color,set()) or comp or flt or interlace not in (0,1):
                raise ValueError("Unsupported PNG dimensions or header")
            size=(w,h)
        elif typ==b"IHDR":raise ValueError("Duplicate PNG header")
        if typ==b"IDAT":idat=True
        if typ==b"IEND":
            if n or not idat or end!=len(data):raise ValueError("Invalid PNG end")
            return {"width":size[0],"height":size[1],"bytes":len(data)}
        i=end
    raise ValueError("Incomplete PNG")

def bounded_read(path):
    path=Path(path)
    if not path.is_file():raise ValueError("Existing PNG file required")
    with path.open("rb") as f:data=f.read(MAX_BYTES+1)
    png_info(data)
    return data

class ChartAssets:
    def __init__(self,root=DEFAULT_ROOT):self.root=Path(root)
    def _path(self,scope,digest):
        scope_check(scope)
        if not re.fullmatch(r"[0-9a-f]{64}",digest):raise ValueError("Invalid chart digest")
        root=self.root.resolve();folder=root/scope;path=folder/(digest+".png")
        if self.root.is_symlink() or folder.is_symlink() or path.is_symlink() or path.resolve()!=path:
            raise ValueError("Linked chart paths unsupported")
        return path
    def read(self,*,scope,reference):
        scope_check(scope)
        m=REF.fullmatch(reference) if isinstance(reference,str) else None
        if not m or m[1]!=scope:raise ValueError("Not a local chart reference in selected scope")
        data=bounded_read(self._path(scope,m[2]))
        if sha256(data).hexdigest()!=m[2]:raise ValueError("Chart hash mismatch")
        return data
    def add_bytes(self,*,scope,data):
        scope_check(scope);png_info(data)
        digest=sha256(data).hexdigest();reference=f"local-chart:{scope}:{digest}"
        path=self._path(scope,digest);path.parent.mkdir(parents=True,exist_ok=True)
        path=self._path(scope,digest)
        if path.exists():self.read(scope=scope,reference=reference)
        else:
            created=False
            try:
                with path.open("xb") as f:
                    created=True;f.write(data)
            except FileExistsError:self.read(scope=scope,reference=reference)
            except BaseException:
                if created:path.unlink(missing_ok=True)
                raise
        return reference
    def add(self,*,scope,source):
        return self.add_bytes(scope=scope,data=bounded_read(source))
