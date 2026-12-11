:ON ERROR EXIT
USE EVPlanning_Staging;
GO
IF (SELECT COUNT(*) FROM sys.tables WHERE schema_id=SCHEMA_ID('dbo') AND name IN
 ('LoadBatch','SourceFile','RejectRow','Station','Observation','Population','Commune','CellCommune','Road','Candidate','LoadStep')) <> 11
 THROW 51001,'Missing staging objects',1;
GO
USE EVPlanning_DW;
GO
IF (SELECT COUNT(*) FROM sys.tables WHERE schema_id=SCHEMA_ID('dbo') AND name IN
 ('SourceVersion','SourceSet','DimProvince','DimCommune','DimCell','DimStation','DimDate','DimHour','DimRoadClass','DimMethod',
  'DimScenario','DimCandidate','BridgeCellCommune','AnalysisRun','TelemetryProfile','FactStationSnapshot','FactStationHour',
  'FactCellPopulation','FactCellRoad','FactCellCoverage','FactCandidateCellGain')) <> 21
 THROW 51002,'Missing warehouse objects',1;
IF (SELECT COUNT(*) FROM sys.views WHERE schema_id=SCHEMA_ID('dbo') AND name IN
 ('vCandidateCellGain','vCandidateSummary','vProvinceCoverage','vMethodComparison')) <> 4
 THROW 51003,'Missing reporting views',1;
IF EXISTS (SELECT 1 FROM sys.foreign_keys WHERE is_disabled=1 OR is_not_trusted=1)
 THROW 51004,'Untrusted or disabled foreign key',1;
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE object_id=OBJECT_ID('dbo.AnalysisRun') AND name='UX_Run_Public' AND is_unique=1 AND has_filter=1 AND is_disabled=0)
 THROW 51005,'Published run uniqueness missing',1;
SELECT t.name AS TableName,i.name AS PrimaryKey,c.name AS GrainColumn,k.key_ordinal
FROM sys.tables t JOIN sys.indexes i ON i.object_id=t.object_id AND i.is_primary_key=1
JOIN sys.index_columns k ON k.object_id=i.object_id AND k.index_id=i.index_id
JOIN sys.columns c ON c.object_id=t.object_id AND c.column_id=k.column_id
WHERE t.name LIKE 'Fact%' ORDER BY t.name,k.key_ordinal;
GO
