"""Coverage scenarios and reconciliation against independent step-2 references."""
import csv
import hashlib
import json
from functools import lru_cache
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import shapely

from load import PROFILE, PROJECT, RULES, check, digest
from warehouse import rows, scalar, rule_hash

def spatial_rule():
    return hashlib.sha256(rule_hash()+digest(Path(__file__))).digest()

def boxes(points):
    # Envelope wider than 5 km across all Vietnamese latitudes; exact gate below.
    lat,lon=points.T
    dy=5/110.0
    dx=dy/np.cos(np.radians(lat))
    return shapely.box(lon-dx,lat-dy,lon+dx,lat+dy)

def ranges(a,b):
    lat1,lon1=np.radians(a).T
    lat2,lon2=np.radians(b).T
    u=np.sin((lat1-lat2)/2)**2+np.cos(lat1)*np.cos(lat2)*np.sin((lon1-lon2)/2)**2
    return RULES["coverage"]["earth_radius_km"]*2*np.arcsin(np.sqrt(np.clip(u,0,1)))

def json_rows(c,table,columns,data):
    for i in range(0,len(data),3000):
        payload=json.dumps([[int(v) if typ=="int" else float(v) for v,(_,typ) in zip(row,columns)] for row in data[i:i+3000]],allow_nan=False)
        spec=",".join(f"{col} {typ} '$[{j}]'" for j,(col,typ) in enumerate(columns))
        c.execute(f"INSERT {table} SELECT * FROM OPENJSON(CAST(? AS nvarchar(max))) WITH ({spec})",payload)

@lru_cache(maxsize=3)
def reference(filename):
    with (PROFILE/filename).open(encoding="utf-8-sig",newline="") as inp:
        return list(csv.DictReader(inp))

def compare(c,run,baseline,radius):
    specifications=[
        ("coverage_by_province.csv","vProvinceCoverage","",["province_code"],
         "v.KnownPopulation,v.CoveredPopulation,v.UncoveredPopulation,v.CoverageRate",
         ["known_population","covered_population","uncovered_population","coverage_rate"]),
        ("candidate_gains.csv","vCandidateSummary",",v.CandidateId",["province_code","candidate_id"],
         "v.ReachablePopulation,v.AdditionalPopulation,v.OverlapPopulation",
         ["reachable_population","additional_population","overlap_population"]),
        ("baseline_method_comparison.csv","vMethodComparison",",v.MethodCode",["province_code","method"],
         "v.CandidateId,v.KnownPopulation,v.CoveredPopulation,v.AdditionalPopulation,v.AfterCoveredPopulation,v.AfterCoverageRate",
         ["selected_candidate","known_population","before_covered_population","additional_population","after_covered_population","after_coverage_rate"])]
    counts={}
    for filename,view,extra,keys,measures,names in specifications:
        expected={tuple(r[k] for k in keys):r for r in reference(filename) if r["baseline"]==baseline and int(r["radius_km"])==radius}
        result=rows(c,f"SELECT p.ProvinceCode{extra},{measures} FROM dbo.{view} v JOIN DimProvince p ON p.ProvinceKey=v.ProvinceKey WHERE v.RunKey=?",run)
        for row in result:
            key=row[:len(keys)]
            e=expected.pop(key)
            for name,value in zip(names,row[len(keys):]):
                if name=="selected_candidate":
                    valid=(value or "")==e[name]
                else:
                    valid=value is not None and abs(float(value)-float(e[name]))<(1e-9 if name.endswith("rate") else 1e-5)
                check(valid,(baseline,radius,view,key,name,value,e[name]))
        check(not expected,("missing rows",view))
        counts[view]=len(result)
    return counts

def published(c,setkey):
    return rows(c,"SELECT r.RunKey,d.Baseline,d.RadiusKm FROM AnalysisRun r JOIN DimScenario d ON d.ScenarioKey=r.ScenarioKey WHERE r.SetKey=? AND r.RuleHash=? AND r.Status='PUBLISHED' ORDER BY d.Baseline,d.RadiusKm",setkey,spatial_rule())

def publish(c,k,setkey,batch):
    existing={(b,r) for _,b,r in published(c,setkey)}
    if len(existing)==9:
        print("Reusing nine published scenarios")
        return
    cell_data=np.array(rows(c,"SELECT d.CellKey,d.CenterLat,d.CenterLng FROM DimCell d WHERE EXISTS(SELECT 1 FROM BridgeCellCommune b WHERE b.CellKey=d.CellKey AND b.BridgeVersion=?)",k["BridgeVersion"]))
    cellkeys,xy=cell_data[:,0],cell_data[:,1:]
    tree=shapely.STRtree(shapely.points(xy[:,1],xy[:,0]))
    candidates=np.array(rows(c,"SELECT CandidateKey,Lat,Lng FROM DimCandidate WHERE ProvinceKey IS NOT NULL AND CandidateVersion=? AND AdminVersion=?",k["CandidateVersion"],k["AdminVersion"]))
    cxy=candidates[:,1:]
    a,b=tree.query(boxes(cxy))
    dist=ranges(cxy[a],xy[b])
    keep=dist<=5
    c.execute("CREATE TABLE #pairs (cand int,cell int,km float)")
    json_rows(c,"#pairs",[("cand","int"),("cell","int"),("km","float")],np.column_stack([candidates[a,0],cellkeys[b],dist])[keep])
    c.execute("CREATE CLUSTERED INDEX i_pair ON #pairs(cand,cell)")
    c.execute("CREATE TABLE #nearby (cell int PRIMARY KEY,km float)")
    for label,condition in [("OPERATIONAL_CLEAN","OpStatus='OPERATIONAL' AND SuspectCoordinates=0"),
                          ("INSTALLED_CLEAN","OpStatus IN ('OPERATIONAL','MAINTENANCE') AND SuspectCoordinates=0"),
                          ("OPERATIONAL_WITH_SUSPECT","OpStatus='OPERATIONAL'")]:
        stations=np.array(rows(c,f"SELECT Lat,Lng FROM FactStationSnapshot WHERE StationVersion=? AND {condition}",k["StationVersion"]))
        check(len(stations)=={"OPERATIONAL_CLEAN":15739,"INSTALLED_CLEAN":18853,"OPERATIONAL_WITH_SUSPECT":15854}[label],"station baseline")
        nearest=np.full(len(xy),np.inf)
        index=shapely.STRtree(shapely.points(stations[:,1],stations[:,0]))
        for offset in range(0,len(xy),16000):
            chunk=xy[offset:offset+16000]
            left,right=index.query(boxes(chunk))
            np.minimum.at(nearest,offset+left,ranges(chunk[left],stations[right]))
        c.execute("TRUNCATE TABLE #nearby")
        keep=nearest<=5
        json_rows(c,"#nearby",[("cell","int"),("km","float")],np.column_stack([cellkeys[keep],nearest[keep]]))
        c.commit()
        for radius in (1,3,5):
            if (label,radius) in existing:
                continue
            print(label,radius,"km",flush=True)
            scenario=scalar(c,"SELECT ScenarioKey FROM DimScenario WHERE Baseline=? AND RadiusKm=?",label,radius)
            run=scalar(c,"INSERT AnalysisRun(SetKey,ScenarioKey,RuleHash,StageBatchId,Status) OUTPUT inserted.RunKey VALUES(?,?,?,?,'BUILDING')",setkey,scenario,spatial_rule(),batch)
            c.commit()
            try:
                c.execute("""INSERT FactCellCoverage(RunKey,CellKey,CommuneKey,IsCovered,PopulationAllocated)
                        SELECT ?,b.CellKey,b.CommuneKey,IIF(n.km<=?,1,0),p.Population*b.Weight
                        FROM BridgeCellCommune b LEFT JOIN FactCellPopulation p ON p.CellKey=b.CellKey AND p.PopVersion=?
                        LEFT JOIN #nearby n ON n.cell=b.CellKey WHERE b.BridgeVersion=?""",run,radius,k["PopVersion"],k["BridgeVersion"])
                check(scalar(c,"SELECT COUNT_BIG(*) FROM FactCellCoverage WHERE RunKey=?",run)==395276,"coverage rows")
                check(scalar(c,"SELECT COUNT(DISTINCT CellKey) FROM FactCellCoverage WHERE RunKey=? AND PopulationAllocated IS NULL",run)==11523,"missing population")
                c.execute("""INSERT FactCandidateCellGain SELECT f.RunKey,p.cand,f.CellKey,f.CommuneKey
                      FROM #pairs p JOIN DimCandidate d ON d.CandidateKey=p.cand
                      JOIN FactCellCoverage f ON f.RunKey=? AND f.CellKey=p.cell
                      JOIN DimCommune a ON a.CommuneKey=f.CommuneKey AND a.ProvinceKey=d.ProvinceKey WHERE p.km<=?""",run,radius)
                c.commit()
                c.execute("UPDATE AnalysisRun SET Status='PUBLISHED',FinishedUtc=SYSUTCDATETIME() WHERE RunKey=?",run)
                compare(c,run,label,radius)
                c.commit()
            except Exception:
                c.rollback()
                c.execute("UPDATE AnalysisRun SET Status='FAILED',FinishedUtc=SYSUTCDATETIME() WHERE RunKey=?",run)
                c.commit()
                raise

def verify(c,setkey,report=False):
    runs=published(c,setkey)
    check(len(runs)==9,"Need nine published scenarios")
    totals={}
    for run,b,r in runs:
        for view,count in compare(c,run,b,r).items():
            totals[view]=totals.get(view,0)+count
    check(list(totals.values())==[306,26415,918],totals)
    # Simulate a partial retry using real metadata and one coverage row. Roll back
    # the fixture so the earlier published run remains the only visible result.
    original=runs[0][0]
    retry=scalar(c,"INSERT AnalysisRun(SetKey,ScenarioKey,RuleHash,StageBatchId,Status) OUTPUT inserted.RunKey SELECT SetKey,ScenarioKey,RuleHash,StageBatchId,'BUILDING' FROM AnalysisRun WHERE RunKey=?",original)
    c.execute("INSERT FactCellCoverage(RunKey,CellKey,CommuneKey,IsCovered,PopulationAllocated) SELECT TOP(1) ?,CellKey,CommuneKey,IsCovered,PopulationAllocated FROM FactCellCoverage WHERE RunKey=?",retry,original)
    c.execute("UPDATE AnalysisRun SET Status='FAILED',FinishedUtc=SYSUTCDATETIME() WHERE RunKey=?",retry)
    for v in ("vCandidateCellGain","vCandidateSummary","vProvinceCoverage","vMethodComparison"):
        check(scalar(c,f"SELECT COUNT(*) FROM dbo.{v} WHERE RunKey=?",retry)==0,v)
    check(scalar(c,"SELECT COUNT(*) FROM vProvinceCoverage WHERE RunKey=?",original)==34,"previous run visibility")
    c.rollback()
    result={"checked_utc":datetime.now(timezone.utc).isoformat(),"set_key":setkey,
            "published_runs":[dict(run_key=r,baseline=b,radius_km=k) for r,b,k in runs],
            "matched_rows":totals,"failed_run_visibility":"passed","fact_counts":{}}
    for table in ["FactStationSnapshot","FactStationHour","FactCellPopulation","FactCellRoad","FactCellCoverage","FactCandidateCellGain"]:
        result["fact_counts"][table]=scalar(c,f"SELECT COUNT_BIG(*) FROM dbo.{table}")
    if report:
        (PROJECT/"09_Validation/BUOC_6_KET_QUA.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(json.dumps(result),flush=True)

