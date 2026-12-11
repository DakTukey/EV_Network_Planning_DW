"""Transform the selected and versioned staging batch into dimensional facts."""
import hashlib
import json
from pathlib import Path

import h3
import numpy as np
import shapely

from load import CONFIG, DW, FILES, MANIFEST, PATHS, PROFILE, PROJECT, ROAD_CLASSES, RULES
from load import check, db, digest, insert_many, ready

def scalar(c,sql,*args):
    return c.execute(sql,*args).fetchval()

def rows(c,sql,*args):
    return [tuple(row) for row in c.execute(sql,*args).fetchall()]

def stage_views(c,batch):
    # CTE body names are fixed program constants. Filter each source by its batch.
    return {t:f"(SELECT t.* FROM EVPlanning_Staging.dbo.{t} t JOIN EVPlanning_Staging.dbo.SourceFile f ON f.FileId=t.FileId WHERE f.BatchId={int(batch)})" for t in PATHS}

def rule_hash():
    paths=[CONFIG,Path(__file__),PROJECT/"04_ETL/load.py",PROJECT/"05_SQL/04_ReportingViews.sql"]
    return hashlib.sha256(b"".join(digest(p) for p in paths)).digest()

def source_set(c):
    keys={}
    for table,role,col in [
        ("Station","station","StationVersion"),("Observation","telemetry","TelemetryVersion"),
        ("Population","population","PopVersion"),("Commune","admin","AdminVersion"),
        ("CellCommune","bridge","BridgeVersion"),("Road","road","RoadVersion"),("Candidate","candidate","CandidateVersion")]:
        rel=PATHS[table]
        parts=sorted((f["path"],f["sha256"]) for f in FILES if f["path"]==rel or
                     (table=="Station" and f["path"].startswith(rel)) or
                     (table in ("Station","CellCommune") and f["path"]==PATHS["Commune"]))
        fh=hashlib.sha256(json.dumps(parts).encode()).digest()
        key=scalar(c,"SELECT VersionKey FROM dbo.SourceVersion WHERE SourceRole=? AND ContentHash=?",role,fh)
        if key is None:
            key=scalar(c,"INSERT dbo.SourceVersion(SourceRole,ContentHash,Vintage) OUTPUT inserted.VersionKey VALUES(?,?,?)",role,fh,"WorldPop 2025" if table=="Population" else RULES["source_snapshot_id"])
        keys[col]=key
    sh=digest(MANIFEST)
    sid=scalar(c,"SELECT SetKey FROM dbo.SourceSet WHERE SetHash=?",sh)
    if sid is None:
        sid=scalar(c,f"INSERT dbo.SourceSet(SetHash,{','.join(keys)}) OUTPUT inserted.SetKey VALUES(?,?,?,?,?,?,?,?)",sh,*keys.values())
    return keys,sid

def chunks(c,table,cols,records,n=4000):
    buffer=[]
    for row in records:
        buffer.append(row)
        if len(buffer)==n:
            insert_many(c,table,cols,buffer)
            buffer=[]
    insert_many(c,table,cols,buffer)

def base(c,k,s,batch):
    st,com,br,pop,road,can=(s[t] for t in ("Station","Commune","CellCommune","Population","Road","Candidate"))
    sv,av,bv,pv,rv,cv=(k[t] for t in ("StationVersion","AdminVersion","BridgeVersion","PopVersion","RoadVersion","CandidateVersion"))
    c.execute(f"INSERT dbo.DimProvince SELECT DISTINCT {av},matinh,tentinh FROM {com} s")
    c.execute(f"INSERT dbo.DimCommune SELECT p.ProvinceKey,s.maxa,s.tenxa,s.geom_wkb FROM {com} s JOIN DimProvince p ON p.AdminVersion={av} AND p.ProvinceCode=s.matinh")
    c.execute(f"INSERT dbo.DimStation SELECT DISTINCT s.station_id FROM {st} s WHERE NOT EXISTS(SELECT 1 FROM DimStation d WHERE d.StationId=s.station_id)")
    cell_union=" UNION ".join(f"SELECT h3_r8 FROM {src} t WHERE h3_r8 IS NOT NULL" for src in (st,br,pop,road))
    missing=rows(c,f"SELECT h3_r8 FROM ({cell_union}) u EXCEPT SELECT H3 FROM DimCell")
    chunks(c,"DimCell",["H3","CenterLat","CenterLng"],((h,*h3.cell_to_latlng(h)) for h, in missing))
    insert_many(c,"DimRoadClass",["RoadClass"],[(r,) for r in ROAD_CLASSES])
    insert_many(c,"DimMethod",["MethodCode"],[(r,) for r in ("B0","B1","P")])
    insert_many(c,"DimHour",["HourKey"],[(i,) for i in range(24)])
    insert_many(c,"DimScenario",["Baseline","RadiusKm"],[(b,r) for b in ("OPERATIONAL_CLEAN","INSTALLED_CLEAN","OPERATIONAL_WITH_SUSPECT") for r in (1,3,5)])
    commune_join=f"DimCommune a JOIN DimProvince p ON p.ProvinceKey=a.ProvinceKey AND p.AdminVersion={av}"
    c.execute(f"INSERT BridgeCellCommune SELECT {bv},d.CellKey,a.CommuneKey,b.w FROM {br} b JOIN DimCell d ON d.H3=b.h3_r8 JOIN ({commune_join}) ON a.CommuneCode=b.commune_code")
    check(scalar(c,"SELECT COUNT(*) FROM BridgeCellCommune WHERE BridgeVersion=?",bv)==395276,"bridge count")
    check(scalar(c,"SELECT MAX(err) FROM (SELECT ABS(SUM(Weight)-1) err FROM BridgeCellCommune WHERE BridgeVersion=? GROUP BY CellKey) t",bv)<1e-9,"bridge weights")
    c.execute(f"""INSERT FactStationSnapshot
      SELECT {sv},d.StationKey,s.station_code,s.name,s.address,s.operator,s.station_type,s.op_status,
        CASE WHEN EXISTS(SELECT 1 FROM OPENJSON(s.quality_flags) WHERE value='DUP_COORD_SUSPECT') THEN 1 ELSE 0 END,
        h.CellKey,a.CommuneKey,s.lat,s.lng FROM {st} s JOIN DimStation d ON d.StationId=s.station_id
        LEFT JOIN DimCell h ON h.H3=s.h3_r8 LEFT JOIN ({commune_join}) ON a.CommuneCode=s.commune_code AND p.ProvinceCode=s.admin_l1_code
        WHERE s.is_operational=1 AND s.access='PUBLIC' AND s.is_primary=1 AND s.coord_resolved=1 AND s.vehicle_class='CAR'
          AND s.lat BETWEEN -90 AND 90 AND s.lng BETWEEN -180 AND 180""")
    c.execute(f"INSERT FactCellPopulation SELECT {pv},h.CellKey,s.pop FROM {pop} s JOIN DimCell h ON h.H3=s.h3_r8")
    values=",".join(f"('{r}',t.m_{r})" for r in ROAD_CLASSES)
    c.execute(f"INSERT FactCellRoad SELECT {rv},h.CellKey,v.cls,v.m FROM {road} t JOIN DimCell h ON h.H3=t.h3_r8 CROSS APPLY (VALUES {values}) v(cls,m)")
    for name,expected in [("DimProvince",34),("DimCommune",3321),("FactStationSnapshot",19017),("FactCellPopulation",303319),("FactCellRoad",255052*9)]:
        check(scalar(c,f"SELECT COUNT_BIG(*) FROM {name}")==expected,name)
    geometries=rows(c,f"SELECT p.ProvinceKey,p.ProvinceCode,a.BoundaryWkb FROM {commune_join}")
    shapes={}
    for key,code,g in geometries:
        shapes.setdefault((key,code),[]).append(bytes(g))
    areas=[(key,code,shapely.union_all(shapely.from_wkb(gs))) for (key,code),gs in shapes.items()]
    candidates=rows(c,f"SELECT candidate_id,lat,lng,anchor_type,source_ref,admin_l1_code FROM {can} t WHERE is_existing=0 AND anchor_type<>'gapfill_synthetic' ORDER BY candidate_id")
    points=shapely.points([x[2] for x in candidates],[x[1] for x in candidates])
    contains=np.stack([shapely.covers(poly,points) for _,_,poly in areas]).T
    decisions=[]
    for record,flags in zip(candidates,contains):
        matches=np.flatnonzero(flags)
        key=None
        if len(matches)==1:
            key,code,_=areas[matches[0]]
            decision="CONFIRMED" if code==record[-1] else "RELABELLED_UNIQUE_POLYGON"
        else:
            decision="EXCLUDED_NO_POLYGON" if not len(matches) else "EXCLUDED_MULTIPLE_PROVINCES"
        decisions.append((cv,av,*record,key,decision))
    chunks(c,"DimCandidate","CandidateVersion AdminVersion CandidateId Lat Lng AnchorType SourceRef SourceProvinceCode ProvinceKey Decision".split(),decisions)
    check(sum(r[-2] is not None for r in decisions)==2935,"candidate scope")
    check(sum(r[-1]=="RELABELLED_UNIQUE_POLYGON" for r in decisions)==4,"candidate relabel")
    check(sum(r[-1]=="EXCLUDED_NO_POLYGON" for r in decisions)==5,"candidate excluded")

def telemetry(c,k,batch):
    """One member contains one complete station history. Bound the sort by file ID."""
    expected=json.loads((PROFILE.parent/"step2/telemetry_gap_cap_sensitivity.json").read_text())
    tv,sv=k["TelemetryVersion"],k["StationVersion"]
    files=rows(c,"SELECT FileId FROM EVPlanning_Staging.dbo.SourceFile WHERE BatchId=? AND RelativePath=? ORDER BY FileId",batch,PATHS["Observation"])
    check(len(files)==19218,"telemetry members")
    profiles={n:scalar(c,"INSERT dbo.TelemetryProfile(TelemetryVersion,StationVersion,RuleHash,CapSeconds) OUTPUT inserted.ProfileKey VALUES(?,?,?,?)",tv,sv,rule_hash(),n) for n in (900,300,1800)}
    bounds=rows(c,"SELECT MIN(timestamp_ms),MAX(timestamp_ms) FROM EVPlanning_Staging.dbo.Observation t JOIN EVPlanning_Staging.dbo.SourceFile f ON f.FileId=t.FileId WHERE f.BatchId=?",batch)[0]
    from datetime import datetime,timedelta,timezone
    local=timezone(timedelta(hours=7))
    day=datetime.fromtimestamp(bounds[0]/1000,local).date()
    last=datetime.fromtimestamp(bounds[1]/1000,local).date()
    while day<=last:
        c.execute("INSERT DimDate VALUES(?)",day)
        day+=timedelta(days=1)
    for i in range(0,len(files),200):
        lo,hi=files[i][0],files[min(i+199,len(files)-1)][0]
        # Scoped to the verified archive. Exact duplicate samples collapse before LEAD.
        sql=f"""SELECT o.FileId,o.station_code,o.timestamp_ms,MIN(o.n_cars_charging) cars,MAX(o.n_cars_charging) mx
        INTO #observed FROM EVPlanning_Staging.dbo.Observation o JOIN EVPlanning_Staging.dbo.SourceFile f ON f.FileId=o.FileId
        WHERE f.BatchId={batch} AND o.FileId BETWEEN {lo} AND {hi} GROUP BY o.FileId,o.station_code,o.timestamp_ms;
        IF EXISTS(SELECT 1 FROM #observed WHERE cars<>mx) THROW 51012,'Conflicting sample values',1;
        WITH seq AS (SELECT *, LEAD(timestamp_ms) OVER(PARTITION BY FileId ORDER BY timestamp_ms) nxt FROM #observed),
        timed AS (SELECT s.StationKey,s.CommuneKey,q.cars,DATEADD(hour,7+CAST(timestamp_ms/3600000 AS int),CONVERT(datetime2,'19700101')) hr,
          3600000-(timestamp_ms%3600000) until_end, nxt-timestamp_ms until_next FROM seq q JOIN FactStationSnapshot s ON s.StationVersion={sv} AND s.StationCode=q.station_code),
        pieces AS (SELECT *, (SELECT MIN(ms) FROM (VALUES(until_end),(until_next),(CAST(pr.cap AS bigint)*1000)) v(ms)) AS dt
          FROM timed CROSS JOIN (VALUES {','.join(f'({p},{n})' for n,p in profiles.items())}) pr(profile,cap))
        INSERT dbo.FactStationHour SELECT profile,StationKey,CONVERT(date,hr),DATEPART(hour,hr),CommuneKey,
           SUM(dt*CAST(cars AS bigint))/1000.0,SUM(dt)/1000.0,COUNT(*),MAX(cars)
           FROM pieces GROUP BY profile,StationKey,hr,CommuneKey;
        DROP TABLE #observed;"""
        c.execute(sql)
        if i%4000==0:
            print("Station hours",i,"/",len(files),flush=True)
    for cap,p in profiles.items():
        n,st,cs,sec=rows(c,"SELECT SUM(CAST(SampleCount AS bigint)),COUNT(DISTINCT StationKey),SUM(CarSeconds),SUM(CoveredSeconds) FROM FactStationHour WHERE ProfileKey=?",p)[0]
        check((n,st)==(18038335,18818),"station-hour samples")
        check(abs(float(cs)-expected[str(cap)]["car_seconds"])<0.001 and abs(float(sec)-expected[str(cap)]["covered_seconds"])<0.001,"station-hour weighted totals")

def foundation(c,k,s,batch):
    existing=rows(c,"SELECT CapSeconds FROM TelemetryProfile WHERE TelemetryVersion=? AND StationVersion=? AND RuleHash=?",k["TelemetryVersion"],k["StationVersion"],rule_hash())
    if existing:
        check(sorted(x[0] for x in existing)==[300,900,1800],"incomplete profiles")
        return
    # Shared dimensions and all four facts become visible in one transaction.
    base(c,k,s,batch)
    telemetry(c,k,batch)

def run(phase):
    c=db(DW)
    try:
        batch=ready(c)
        check(batch is not None,"Missing READY staging batch")
        k,setkey=source_set(c)
        if phase=="foundation":
            foundation(c,k,stage_views(c,batch),batch)
        else:
            from scenarios import publish, verify
            if phase=="coverage":
                publish(c,k,setkey,batch)
            else:
                verify(c,setkey,report=True)
        c.commit()
    finally:
        c.close()

