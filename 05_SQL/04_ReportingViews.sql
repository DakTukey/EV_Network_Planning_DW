:ON ERROR EXIT
USE EVPlanning_DW;
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;
GO
CREATE OR ALTER VIEW dbo.vCandidateCellGain AS
SELECT g.RunKey,g.CandidateKey,g.CellKey,g.CommuneKey,
       c.PopulationAllocated AS ReachablePopulation,
       c.UncoveredPopulation AS AdditionalPopulation,c.CoveredPopulation AS OverlapPopulation
FROM dbo.FactCandidateCellGain g
JOIN dbo.AnalysisRun r ON r.RunKey=g.RunKey AND r.Status='PUBLISHED'
JOIN dbo.FactCellCoverage c ON c.RunKey=g.RunKey AND c.CellKey=g.CellKey AND c.CommuneKey=g.CommuneKey;
GO
CREATE OR ALTER VIEW dbo.vCandidateSummary AS
WITH totals AS (
    SELECT RunKey,CandidateKey,SUM(ReachablePopulation) AS ReachablePopulation,
           SUM(AdditionalPopulation) AS AdditionalPopulation,SUM(OverlapPopulation) AS OverlapPopulation,
           COUNT(DISTINCT CASE WHEN ReachablePopulation IS NULL THEN CellKey END) AS MissingCells
    FROM dbo.vCandidateCellGain GROUP BY RunKey,CandidateKey
)
SELECT r.RunKey,d.ProvinceKey,d.CandidateKey,d.CandidateId,
       COALESCE(t.ReachablePopulation,0) AS ReachablePopulation,
       COALESCE(t.AdditionalPopulation,0) AS AdditionalPopulation,
       COALESCE(t.OverlapPopulation,0) AS OverlapPopulation,COALESCE(t.MissingCells,0) AS MissingCells
FROM dbo.AnalysisRun r
JOIN dbo.SourceSet s ON s.SetKey=r.SetKey
JOIN dbo.DimCandidate d ON d.CandidateVersion=s.CandidateVersion AND d.AdminVersion=s.AdminVersion
LEFT JOIN totals t ON t.RunKey=r.RunKey AND t.CandidateKey=d.CandidateKey
WHERE r.Status='PUBLISHED' AND d.ProvinceKey IS NOT NULL;
GO
CREATE OR ALTER VIEW dbo.vProvinceCoverage AS
WITH totals AS (
    SELECT c.RunKey,a.ProvinceKey,SUM(c.PopulationAllocated) AS KnownPopulation,
           SUM(c.CoveredPopulation) AS CoveredPopulation,
           COUNT(DISTINCT CASE WHEN c.PopulationAllocated IS NULL THEN c.CellKey END) AS MissingCells
    FROM dbo.FactCellCoverage c JOIN dbo.DimCommune a ON a.CommuneKey=c.CommuneKey
    GROUP BY c.RunKey,a.ProvinceKey
)
SELECT r.RunKey,p.ProvinceKey,t.KnownPopulation,t.CoveredPopulation,
       t.KnownPopulation-t.CoveredPopulation AS UncoveredPopulation,
       t.CoveredPopulation/NULLIF(t.KnownPopulation,0) AS CoverageRate,t.MissingCells
FROM dbo.AnalysisRun r JOIN dbo.SourceSet s ON s.SetKey=r.SetKey
JOIN dbo.DimProvince p ON p.AdminVersion=s.AdminVersion
LEFT JOIN totals t ON t.RunKey=r.RunKey AND t.ProvinceKey=p.ProvinceKey
WHERE r.Status='PUBLISHED';
GO
CREATE OR ALTER VIEW dbo.vMethodComparison AS
WITH ranked AS (
    SELECT v.*,
      ROW_NUMBER() OVER(PARTITION BY RunKey,ProvinceKey ORDER BY ReachablePopulation DESC,CandidateId) AS RankB1,
      ROW_NUMBER() OVER(PARTITION BY RunKey,ProvinceKey ORDER BY AdditionalPopulation DESC,CandidateId) AS RankP
    FROM dbo.vCandidateSummary v
), choices AS (
    SELECT b.RunKey,b.ProvinceKey,m.MethodCode,c.CandidateId,b.KnownPopulation,b.CoveredPopulation,
           CASE WHEN m.MethodCode='B0' THEN 0 ELSE c.AdditionalPopulation END AS AdditionalPopulation,
           CASE WHEN b.KnownPopulation IS NULL OR b.KnownPopulation=0 THEN 'NO_DENOMINATOR'
                WHEN m.MethodCode<>'B0' AND c.CandidateId IS NULL THEN 'NO_CANDIDATE' ELSE 'OK' END AS ResultStatus
    FROM dbo.vProvinceCoverage b CROSS JOIN dbo.DimMethod m
    LEFT JOIN ranked c ON c.RunKey=b.RunKey AND c.ProvinceKey=b.ProvinceKey AND b.KnownPopulation>0
        AND ((m.MethodCode='B1' AND c.RankB1=1) OR (m.MethodCode='P' AND c.RankP=1))
)
SELECT choices.*,CoveredPopulation+AdditionalPopulation AS AfterCoveredPopulation,
       (CoveredPopulation+AdditionalPopulation)/NULLIF(KnownPopulation,0) AS AfterCoverageRate FROM choices;
GO
COMMIT;
GO
