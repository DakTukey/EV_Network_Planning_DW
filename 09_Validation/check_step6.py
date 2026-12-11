"""Read-only checks for the frozen national snapshot after the SSIS load."""
import csv
import json
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "04_ETL"))
from load import DW, PROFILE, ROAD_CLASSES, check, db, ready
from warehouse import rows, scalar


def main():
    c = db(DW)
    try:
        batch = ready(c)
        check(batch is not None, "Missing READY batch")
        totals = dict(rows(c, "SELECT StepName,OutputRows FROM EVPlanning_Staging.dbo.LoadStep WHERE BatchId=? AND Status='OK'", batch))
        check(len(totals) == 7, "Missing source logs")
        expected = {}
        with (PROFILE / "candidate_admin_resolution.csv").open(encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                expected[r["candidate_id"]] = (r["resolved_province_code"], r["status"])
        actual = rows(c, """SELECT d.CandidateId,p.ProvinceCode,d.Decision FROM DimCandidate d
                         LEFT JOIN DimProvince p ON p.ProvinceKey=d.ProvinceKey""")
        check({i: (p or "", s) for i, p, s in actual} == expected, "Candidate province decisions")

        # Compare each cell/class directly so aggregate rounding cannot hide an altered measure.
        vals = ",".join(f"('{r}',s.m_{r})" for r in ROAD_CLASSES)
        differences = scalar(c, f"""WITH src AS (
            SELECT s.h3_r8,v.class,v.m FROM EVPlanning_Staging.dbo.Road s
            JOIN EVPlanning_Staging.dbo.SourceFile f ON f.FileId=s.FileId
            CROSS APPLY (VALUES {vals}) v(class,m) WHERE f.BatchId=?
        ), dst AS (
            SELECT c.H3,d.RoadClass,d.LengthM FROM FactCellRoad d JOIN DimCell c ON c.CellKey=d.CellKey
        ) SELECT COUNT_BIG(*) FROM src FULL JOIN dst ON src.h3_r8=dst.H3 AND src.class=dst.RoadClass
          WHERE src.h3_r8 IS NULL OR dst.H3 IS NULL OR src.m<>dst.LengthM""", batch)
        check(differences == 0, "Road measure mismatch")
        profiles = rows(c, """SELECT p.CapSeconds, COUNT_BIG(*), COUNT(DISTINCT h.StationKey),
                 SUM(CAST(h.SampleCount AS bigint)), SUM(h.CarSeconds), SUM(h.CoveredSeconds)
                 FROM FactStationHour h JOIN TelemetryProfile p ON p.ProfileKey=h.ProfileKey GROUP BY p.CapSeconds""")
        reference = json.loads((PROFILE.parent / "step2/telemetry_gap_cap_sensitivity.json").read_text())
        for cap, n, stations, samples, cs, sec in profiles:
            check((stations, samples) == (18818, 18038335), "Observation totals")
            check(abs(float(cs)-reference[str(cap)]["car_seconds"]) < 0.001, "Car-seconds")
            check(abs(float(sec)-reference[str(cap)]["covered_seconds"]) < 0.001, "Covered seconds")
        evidence = {"batch": batch, "staged_rows": totals, "matched_candidate_decisions": len(actual),
                    "road_measure_mismatches": differences,
                    "station_hour_profiles": [dict(cap_seconds=p, rows=n, stations=s, samples=m,
                                                   car_seconds=str(cs), covered_seconds=str(sec))
                                              for p,n,s,m,cs,sec in profiles]}
        (here / "BUOC_6_DOI_SOAT_NEN.json").write_text(json.dumps(evidence, indent=2), encoding="utf-8")
        print("Verified seven staging sources, candidate geography, road measures and station-hour totals.")
    finally:
        c.close()


if __name__ == "__main__":
    main()
