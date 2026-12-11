"""LocalDB ETL entry point used by the SSIS Control Flow."""
import argparse
import csv
import hashlib
import io
import json
import os
import sys
import tarfile
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
ROOT = PROJECT.parent
sys.path[:0] = [str(ROOT / "tmp/step2_libs"), str(ROOT / "tmp/hf_audit_libs")]
import pyarrow.parquet as pq
import pyodbc
import zstandard

SOURCE = Path(os.environ.get("EV_SOURCE", ROOT / "vgreen-charging-siting-data"))
CONFIG = PROJECT / "03_Profile/source_decisions_v2.json"
RULES = json.loads(CONFIG.read_text(encoding="utf-8"))
PROFILE = PROJECT / "03_Profile/results/step2_v2"
MANIFEST = PROJECT / RULES["source_manifest"]
FILES = json.loads(MANIFEST.read_text(encoding="utf-8"))
STAGE = "EVPlanning_Staging"
DW = "EVPlanning_DW"
ROAD_CLASSES = "MOTORWAY TRUNK PRIMARY SECONDARY TERTIARY LOCAL SERVICE TRACK OTHER".split()
PATHS = {
    "Population": "interim/worldpop/worldpop_pop_2025_h3.parquet",
    "Station": "interim/canonical/stations/",
    "Commune": "interim/vnsdi/communes.parquet",
    "CellCommune": "interim/admin/cell_commune.parquet",
    "Road": "interim/osm/osm_roads_h3.parquet",
    "Candidate": "processed/candidate_sites.parquet",
    "Observation": "interim/evcs_timeseries.tar.zst",
}
def check(ok, message):
    if not ok:
        raise ValueError(message)

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").digest()

def db(name):
    server = os.environ.get("EV_SQL_SERVER", r"(localdb)\MSSQLLocalDB")
    c = pyodbc.connect(f"Driver={{ODBC Driver 17 for SQL Server}};Server={server};Database={name};Trusted_Connection=yes;", timeout=20)
    c.execute("SET XACT_ABORT ON; SET NOCOUNT ON; SET ARITHABORT ON; SET QUOTED_IDENTIFIER ON")
    lock = c.execute("DECLARE @rc int; EXEC @rc=sys.sp_getapplock @Resource='EVStep6',@LockMode='Exclusive',@LockOwner='Session',@LockTimeout=60000; SELECT @rc").fetchval()
    check(lock >= 0, "Another ETL process holds the lock")
    return c

def ready(c):
    return c.execute("SELECT MAX(BatchId) FROM EVPlanning_Staging.dbo.LoadBatch WHERE ManifestHash=? AND Status='READY'", digest(MANIFEST)).fetchval()

def insert_many(c, table, cols, rows):
    if not rows:
        return
    cur = c.cursor()
    cur.fast_executemany = True
    cur.executemany(f"INSERT INTO {table} ({','.join('['+v+']' for v in cols)}) VALUES ({','.join('?' for _ in cols)})", rows)
    cur.close()

def source_file(c, batch, rel, filehash, member=""):
    return c.execute("INSERT dbo.SourceFile(BatchId,RelativePath,MemberPath,FileHash) OUTPUT inserted.FileId VALUES(?,?,?,?)",
                     batch, rel, member, filehash).fetchval()

def stage_parquet(c, table, entry, batch, limit=None):
    rel = entry["path"]
    fid = source_file(c, batch, rel, bytes.fromhex(entry["sha256"]))
    columns = [r[0] for r in c.execute("SELECT name FROM sys.columns WHERE object_id=OBJECT_ID(?) AND column_id>2 ORDER BY column_id","dbo."+table)]
    pf = pq.ParquetFile(SOURCE / rel)
    expected = pf.metadata.num_rows if limit is None else min(limit,pf.metadata.num_rows)
    loaded = 0
    for chunk in pf.iter_batches(batch_size=16 if table=="Commune" else 2048,columns=columns):
        rows = []
        for record in chunk.to_pylist():
            if "quality_flags" in record:
                record["quality_flags"] = json.dumps(record["quality_flags"],ensure_ascii=False)
            loaded += 1
            rows.append((fid,loaded,*(record[x] for x in columns)))
            if loaded == expected:
                break
        # Geometry sizes vary widely. Bind long binary per row, outside the array-binding path.
        if table=="Commune":
            for row in rows:
                c.execute("INSERT dbo.Commune VALUES(?,?,?,?,?,?,?)",*row)
        else:
            insert_many(c,"dbo."+table,["FileId","RowNumber",*columns],rows)
        if loaded == expected:
            break
    check(loaded == expected,rel)
    c.execute("UPDATE dbo.SourceFile SET ExpectedRows=?,LoadedRows=? WHERE FileId=?",expected,loaded,fid)
    return fid

def archive(c, batch, rel):
    total = 0
    pending = []
    with tempfile.TemporaryDirectory(dir=ROOT/"tmp") as temp:
        bulkpath = Path(temp)/"observation.tsv"
        def flush(out):
            out.close()
            if pending:
                quoted = str(bulkpath).replace("'","''")
                c.execute(f"BULK INSERT dbo.Observation FROM '{quoted}' WITH (FIELDTERMINATOR='0x09',ROWTERMINATOR='0x0a',CHECK_CONSTRAINTS,TABLOCK,MAXERRORS=0)")
                c.commit()
                pending.clear()
        out = bulkpath.open("wb")
        try:
            with (SOURCE/rel).open("rb") as inp, zstandard.ZstdDecompressor().stream_reader(inp) as dec, tarfile.open(fileobj=dec,mode="r|") as tar:
                for member in tar:
                    if not member.isfile() or not member.name.endswith(".csv"):
                        continue
                    raw = tar.extractfile(member).read()
                    lines = raw.splitlines()
                    check(lines[0].lstrip(b'\xef\xbb\xbf')==b"timestamp,n_cars_charging",member.name)
                    fid = source_file(c,batch,rel,hashlib.sha256(raw).digest(),member.name)
                    code = Path(member.name).stem.encode("ascii")
                    prefix = str(fid).encode()+b"\t"
                    for n,line in enumerate(lines[1:],1):
                        ts, cars = line.split(b",")
                        check(ts.isdigit() and cars.isdigit(),member.name)
                        out.write(b"\t".join((prefix+str(n).encode(),code,ts,cars))+b"\n")
                    count = len(lines)-1
                    total += count
                    c.execute("UPDATE dbo.SourceFile SET ExpectedRows=?,LoadedRows=? WHERE FileId=?",count,count,fid)
                    pending.append(fid)
                    if len(pending)==400:
                        flush(out)
                        out=bulkpath.open("wb")
            flush(out)
        finally:
            out.close()
    check(total==18630532,"Telemetry input count")

def stage(pilot=False):
    c = db(STAGE)
    try:
        manifest_hash = digest(MANIFEST)
        if pilot:
            row = next(x for x in FILES if x["path"]==PATHS["Population"])
            batch=c.execute("INSERT dbo.LoadBatch(ManifestHash,Status) OUTPUT inserted.BatchId VALUES(?,'LOADING')",manifest_hash).fetchval()
            fid=stage_parquet(c,"Population",row,batch,128)
            expected=pq.ParquetFile(SOURCE/row["path"]).read_row_group(0).slice(0,128).to_pylist()
            actual=c.execute("SELECT h3_r8,pop FROM dbo.Population WHERE FileId=? ORDER BY RowNumber",fid).fetchall()
            check([tuple(r) for r in actual]==[(r["h3_r8"],r["pop"]) for r in expected],"Pilot population")
            c.rollback()
            print("PASS: 128 population cells round-tripped through staging; pilot rolled back")
            return
        for e in FILES:
            check(digest(SOURCE/e["path"]).hex()==e["sha256"],"Source hash: "+e["path"])
        if ready(c):
            print("Reusing verified READY batch",ready(c))
            return
        batch=c.execute("INSERT dbo.LoadBatch(ManifestHash,Status) OUTPUT inserted.BatchId VALUES(?,'LOADING')",manifest_hash).fetchval()
        c.commit()
        try:
            for table,rel in PATHS.items():
                print("Staging",table,flush=True)
                step=c.execute("INSERT dbo.LoadStep(BatchId,StepName,Status) OUTPUT inserted.StepId VALUES(?,?,'RUNNING')",batch,table).fetchval()
                c.commit()
                if table=="Observation":
                    archive(c,batch,rel)
                else:
                    for e in FILES:
                        if e["path"]==rel or (table=="Station" and e["path"].startswith(rel)):
                            stage_parquet(c,table,e,batch)
                pattern=rel+"%" if table=="Station" else rel
                expected=c.execute("SELECT SUM(ExpectedRows) FROM dbo.SourceFile WHERE BatchId=? AND RelativePath LIKE ?",batch,pattern).fetchval()
                count=c.execute(f"SELECT COUNT_BIG(*) FROM dbo.{table} t JOIN dbo.SourceFile f ON f.FileId=t.FileId WHERE f.BatchId=?",batch).fetchval()
                check(count==expected,(table,count,expected))
                c.execute("UPDATE dbo.LoadStep SET InputRows=?,OutputRows=?,RejectedRows=0,FinishedUtc=SYSUTCDATETIME(),Status='OK' WHERE StepId=?",count,count,step)
                c.commit()
            c.execute("UPDATE dbo.LoadBatch SET Status='READY',FinishedUtc=SYSUTCDATETIME() WHERE BatchId=?",batch)
            c.commit()
        except Exception as ex:
            c.rollback()
            c.execute("UPDATE dbo.LoadBatch SET Status='FAILED',FinishedUtc=SYSUTCDATETIME() WHERE BatchId=?",batch)
            c.execute("UPDATE dbo.LoadStep SET Status='FAILED',Message=?,FinishedUtc=SYSUTCDATETIME() WHERE BatchId=? AND Status='RUNNING'",str(ex)[:2000],batch)
            c.commit()
            raise
    finally:
        c.close()

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("phase",choices=["pilot","stage","foundation","coverage","verify"])
    args=parser.parse_args()
    if args.phase in ("stage","pilot"):
        stage(args.phase=="pilot")
    else:
        from warehouse import run
        run(args.phase)

