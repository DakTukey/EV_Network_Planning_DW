SELECT p.ProvinceCode,p.ProvinceName,z.Baseline,CONVERT(int,z.RadiusKm) RadiusKm,
       m.MethodCode,m.CandidateId,m.ResultStatus,m.KnownPopulation,m.CoveredPopulation,
       m.AdditionalPopulation,m.AfterCoveredPopulation
FROM dbo.vMethodComparison AS m
JOIN dbo.DimProvince AS p ON p.ProvinceKey=m.ProvinceKey
JOIN dbo.AnalysisRun AS r ON r.RunKey=m.RunKey
JOIN dbo.DimScenario AS z ON z.ScenarioKey=r.ScenarioKey
WHERE r.SetKey=1 AND r.Status='PUBLISHED'
  AND r.RuleHash=0x2bea5f0dd149545ea9c8131363485c6903469f9ac1bac4a2506f8af7a39d49fa
OPTION (MAXDOP 1);
