"""Verified local single-store bundle of database and referenced chart assets."""
import argparse,json,zipfile,shutil
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from fede_local_journal_backup import (kind_check,snapshot,inspect_copy,manifest,summary,
    write_new,MAX_DB)
from fede_local_chart_assets import ChartAssets,REF,MAX_BYTES,png_info
from fede_local_journal_store import canonical
from fede_2026_asia_pm_candidates import ROOT

PUBLIC=ROOT/"reports/fede_local_journal_bundle_2026-12-09.json"
MAX_ASSETS=4096
MAX_TOTAL=1024*1024*1024
MAX_MANIFEST=2*1024*1024

def inventory(groups,kind):
    """Scan chart fields in ALL retained revisions, never open external references."""
    local=set();external=set()
    for scope,histories in groups.items():
        for history in histories:
            for row in history:
                review=row["review"]
                if kind=="journal":
                    context=review["context"]
                    lists=[context["before_chart_refs"],context["after_chart_refs"]]
                else:
                    fields=review["fields"]
                    lists=[fields["ideal_chart_refs"],*(fields["after_chart_refs"] or {}).values()]
                for refs in lists:
                    if refs is None:continue
                    if not isinstance(refs,list):raise ValueError("Invalid chart list")
                    for ref in refs:
                        if not isinstance(ref,str):raise ValueError("Invalid chart reference")
                        m=REF.fullmatch(ref)
                        if m:
                            if m[1]!=scope:raise ValueError("Cross-scope chart reference")
                            local.add((scope,ref))
                        elif ref.startswith("local-chart:"):raise ValueError("Malformed local chart reference")
                        else:external.add((scope,ref))
    if len(local)>MAX_ASSETS:raise ValueError("Too many referenced assets")
    return sorted(local),len(external)

def member(scope,ref):
    m=REF.fullmatch(ref)
    if m is None or m[1]!=scope:raise ValueError("Invalid asset identity")
    return "assets/"+scope+"/"+m[2]+".png"

def copy_new(source,dest):
    created=False
    try:
        with Path(dest).open("xb") as out:
            created=True
            with Path(source).open("rb") as inp:shutil.copyfileobj(inp,out)
    except BaseException:
        if created:Path(dest).unlink(missing_ok=True)
        raise

def check_archive(archive,kind,stage):
    kind_check(kind)
    stage=Path(stage)
    with zipfile.ZipFile(archive) as z:
        infos=z.infolist()
        names=[i.filename for i in infos]
        if len(names)!=len(set(names)) or len(names)>MAX_ASSETS+2:
            raise ValueError("Duplicate or excessive archive members")
        if not {"database.sqlite3","manifest.json"}<=set(names):
            raise ValueError("Missing required bundle member")
        if sum(i.file_size for i in infos)>MAX_TOTAL:
            raise ValueError("Bundle exceeds total limit")
        if z.getinfo("manifest.json").file_size>MAX_MANIFEST or z.getinfo("database.sqlite3").file_size>MAX_DB:
            raise ValueError("Bundle exceeds member limit")
        m=json.loads(z.read("manifest.json"))
        if not isinstance(m,dict) or m.get("format")!="fede_private_chart_bundle_v1" or m.get("kind")!=kind or m.get("schema_version")!=1:
            raise ValueError("Bundle format/kind mismatch")
        b=z.read("database.sqlite3")
        if m.get("database_sha256")!=sha256(b).hexdigest() or m.get("database_bytes")!=len(b):
            raise ValueError("Database hash mismatch")
        db=stage/"database.sqlite3";write_new(db,b)
        groups=inspect_copy(db,kind)
        if m.get("counts")!=summary(groups) or m.get("history_sha256")!=sha256(canonical(groups).encode("utf-8")).hexdigest():
            raise ValueError("History mismatch")
        local,external=inventory(groups,kind)
        expected={member(scope,ref):(scope,ref) for scope,ref in local}
        if set(names)!={"database.sqlite3","manifest.json",*expected}:
            raise ValueError("Archive assets do not match revision references")
        if m.get("external_reference_count")!=external:raise ValueError("External reference count mismatch")
        assets=ChartAssets(stage/"assets");entries=[]
        for name,(scope,ref) in sorted(expected.items()):
            if z.getinfo(name).file_size>MAX_BYTES:raise ValueError("Asset exceeds limit")
            data=z.read(name);png_info(data)
            digest=sha256(data).hexdigest()
            if digest!=ref.split(":")[-1]:raise ValueError("Asset hash mismatch")
            if assets.add_bytes(scope=scope,data=data)!=ref:raise ValueError("Asset identity mismatch")
            entries.append({"member":name,"sha256":digest,"bytes":len(data)})
        if m.get("assets")!=entries:raise ValueError("Asset manifest mismatch")
    return m

def backup(*,kind,source,assets,destination):
    kind_check(kind)
    with TemporaryDirectory() as td:
        root=Path(td);db=root/"snapshot.sqlite3"
        groups=snapshot(source,db,kind)
        if db.stat().st_size>MAX_DB:raise ValueError("Database exceeds limit")
        local,external=inventory(groups,kind)
        b=db.read_bytes();m=manifest(kind,b,groups)
        m.update(format="fede_private_chart_bundle_v1",external_reference_count=external,
            external_asset_bytes_included=False,unreferenced_assets_included=False,assets=[])
        store=ChartAssets(assets);archive=root/"bundle.zip";total=len(b)
        with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("database.sqlite3",b)
            for scope,ref in local:
                data=store.read(scope=scope,reference=ref)
                total+=len(data)
                if total>MAX_TOTAL-MAX_MANIFEST:raise ValueError("Bundle exceeds total limit")
                name=member(scope,ref);z.writestr(name,data)
                m["assets"].append({"member":name,"sha256":sha256(data).hexdigest(),"bytes":len(data)})
            m["assets"].sort(key=lambda x:x["member"])
            encoded=canonical(m).encode("utf-8")
            if len(encoded)>MAX_MANIFEST:raise ValueError("Manifest exceeds limit")
            z.writestr("manifest.json",encoded)
        checked=root/"checked";checked.mkdir()
        if check_archive(archive,kind,checked)!=m:raise ValueError("Verification mismatch")
        copy_new(archive,destination)
        return m

def verify(*,kind,archive):
    with TemporaryDirectory() as td:return check_archive(archive,kind,Path(td))

def restore(*,kind,archive,destination):
    """Restore to a NEW directory, not a live database or shared assets root."""
    dest=Path(destination)
    with TemporaryDirectory() as td:
        stage=Path(td);m=check_archive(archive,kind,stage)
        dest.mkdir(exist_ok=False)
        # Only files created by this restore are cleaned on normal write failure.
        made=[];dirs=[]
        try:
            for name in ["database.sqlite3",*(a["member"] for a in m["assets"])]:
                target=dest/name
                for parent in reversed(target.parents):
                    if parent==dest or dest not in parent.parents:continue
                    if not parent.exists():parent.mkdir();dirs.append(parent)
                copy_new(stage/name,target);made.append(target)
            if not (dest/"assets").exists():(dest/"assets").mkdir();dirs.append(dest/"assets")
            write_new(dest/"manifest.json",canonical(m).encode("utf-8"));made.append(dest/"manifest.json")
        except BaseException:
            for file in reversed(made):file.unlink(missing_ok=True)
            for folder in reversed(dirs):folder.rmdir()
            dest.rmdir()
            raise
        return m

def build():
    names=("fede_local_journal_backup.py","fede_local_chart_assets.py")
    return {"input_hashes":{n:sha256((ROOT/n).read_bytes()).hexdigest() for n in names},
        "all_revision_references":True,"restore_new_directory_only":True,
        "missing_or_mismatched_local_assets_fail_closed":True,"external_references_followed":False,
        "orphan_assets_included":False,"encrypted":False,"actual_user_data_accessed":False,
        "limits":["single database per bundle","all origins in opportunity backup",
          "external references retained as text only","logical scopes, not authentication",
          "no automatic backup or crash-atomic publication","PNG structural checks, not pixel decoding"],
        "execution_authorized":False,"signals":0,"backtest_trades":0}

def main():
    parser=argparse.ArgumentParser(description="Private SQLite and referenced PNG bundle")
    parser.add_argument("action",choices=("backup","verify","restore","manifest"))
    parser.add_argument("--kind",choices=("journal","opportunities"))
    for k in ("source","assets","archive","destination"):parser.add_argument("--"+k,type=Path)
    args=parser.parse_args()
    if args.action=="manifest":
        PUBLIC.write_text(json.dumps(build(),indent=2)+chr(10),encoding="utf-8");return
    required={"backup":("kind","source","assets","destination"),"verify":("kind","archive"),
        "restore":("kind","archive","destination")}[args.action]
    if any(getattr(args,k) is None for k in required):parser.error("Required: "+", ".join(required))
    m={"backup":backup,"verify":verify,"restore":restore}[args.action](**{k:getattr(args,k) for k in required})
    print(json.dumps({"kind":m["kind"],"counts":m["counts"],"asset_count":len(m["assets"]),
        "external_reference_count":m["external_reference_count"]},indent=2))

if __name__=="__main__":main()
