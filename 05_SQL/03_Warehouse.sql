:ON ERROR EXIT
USE EVPlanning_DW;
GO
SET XACT_ABORT ON;
SET ANSI_NULLS ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET ARITHABORT ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET QUOTED_IDENTIFIER ON;
SET NUMERIC_ROUNDABORT OFF;
BEGIN TRANSACTION;
CREATE TABLE dbo.SourceVersion (
    VersionKey int IDENTITY PRIMARY KEY, SourceRole varchar(20) NOT NULL,
    ContentHash binary(32) NOT NULL, Vintage nvarchar(100) NOT NULL,
    UNIQUE(SourceRole,ContentHash)
);
CREATE TABLE dbo.SourceSet (
    SetKey int IDENTITY PRIMARY KEY, SetHash binary(32) NOT NULL UNIQUE,
    StationVersion int NOT NULL REFERENCES dbo.SourceVersion,
    TelemetryVersion int NOT NULL REFERENCES dbo.SourceVersion,
    PopVersion int NOT NULL REFERENCES dbo.SourceVersion,
    AdminVersion int NOT NULL REFERENCES dbo.SourceVersion,
    BridgeVersion int NOT NULL REFERENCES dbo.SourceVersion,
    RoadVersion int NOT NULL REFERENCES dbo.SourceVersion,
    CandidateVersion int NOT NULL REFERENCES dbo.SourceVersion
);
CREATE TABLE dbo.DimProvince (
    ProvinceKey int IDENTITY PRIMARY KEY, AdminVersion int NOT NULL REFERENCES dbo.SourceVersion,
    ProvinceCode varchar(12) NOT NULL, ProvinceName nvarchar(256) NOT NULL,
    UNIQUE(AdminVersion,ProvinceCode)
);
CREATE TABLE dbo.DimCommune (
    CommuneKey int IDENTITY PRIMARY KEY, ProvinceKey int NOT NULL REFERENCES dbo.DimProvince,
    CommuneCode varchar(12) NOT NULL, CommuneName nvarchar(256) NOT NULL, BoundaryWkb varbinary(max) NOT NULL,
    UNIQUE(ProvinceKey,CommuneCode)
);
CREATE TABLE dbo.DimCell (
    CellKey int IDENTITY PRIMARY KEY, H3 char(15) NOT NULL UNIQUE,
    CenterLat float NOT NULL CHECK(CenterLat BETWEEN -90 AND 90),
    CenterLng float NOT NULL CHECK(CenterLng BETWEEN -180 AND 180)
);
CREATE TABLE dbo.DimStation (
    StationKey int IDENTITY PRIMARY KEY, StationId varchar(100) NOT NULL UNIQUE
);
CREATE TABLE dbo.DimDate (DateKey date NOT NULL PRIMARY KEY);
CREATE TABLE dbo.DimHour (HourKey tinyint NOT NULL PRIMARY KEY CHECK(HourKey BETWEEN 0 AND 23));
CREATE TABLE dbo.DimRoadClass (RoadClass varchar(12) NOT NULL PRIMARY KEY);
CREATE TABLE dbo.DimMethod (MethodCode varchar(2) NOT NULL PRIMARY KEY CHECK(MethodCode IN ('B0','B1','P')));
CREATE TABLE dbo.DimScenario (
    ScenarioKey int IDENTITY PRIMARY KEY, Baseline varchar(32) NOT NULL
    CHECK(Baseline IN ('OPERATIONAL_CLEAN','INSTALLED_CLEAN','OPERATIONAL_WITH_SUSPECT')),
    RadiusKm tinyint NOT NULL CHECK(RadiusKm IN (1,3,5)), UNIQUE(Baseline,RadiusKm)
);
CREATE TABLE dbo.DimCandidate (
    CandidateKey int IDENTITY PRIMARY KEY, CandidateVersion int NOT NULL REFERENCES dbo.SourceVersion,
    AdminVersion int NOT NULL REFERENCES dbo.SourceVersion, CandidateId varchar(100) COLLATE Latin1_General_100_BIN2 NOT NULL,
    Lat float NOT NULL CHECK(Lat BETWEEN -90 AND 90), Lng float NOT NULL CHECK(Lng BETWEEN -180 AND 180),
    AnchorType varchar(100) NOT NULL, SourceRef nvarchar(512) NOT NULL, SourceProvinceCode varchar(12) NULL,
    ProvinceKey int NULL REFERENCES dbo.DimProvince, Decision varchar(40) NOT NULL,
    CHECK((Decision IN ('CONFIRMED','RELABELLED_UNIQUE_POLYGON') AND ProvinceKey IS NOT NULL) OR
          (Decision IN ('EXCLUDED_NO_POLYGON','EXCLUDED_MULTIPLE_PROVINCES') AND ProvinceKey IS NULL)),
    UNIQUE(CandidateVersion,AdminVersion,CandidateId)
);
CREATE TABLE dbo.BridgeCellCommune (
    BridgeVersion int NOT NULL REFERENCES dbo.SourceVersion, CellKey int NOT NULL REFERENCES dbo.DimCell,
    CommuneKey int NOT NULL REFERENCES dbo.DimCommune, Weight float NOT NULL CHECK(Weight BETWEEN 0 AND 1),
    PRIMARY KEY(BridgeVersion,CellKey,CommuneKey)
);
CREATE TABLE dbo.AnalysisRun (
    RunKey bigint IDENTITY PRIMARY KEY, SetKey int NOT NULL REFERENCES dbo.SourceSet,
    ScenarioKey int NOT NULL REFERENCES dbo.DimScenario, RuleHash binary(32) NOT NULL,
    StageBatchId bigint NOT NULL, Status varchar(12) NOT NULL CHECK(Status IN ('BUILDING','PUBLISHED','FAILED','SUPERSEDED')),
    StartedUtc datetime2(3) NOT NULL DEFAULT SYSUTCDATETIME(), FinishedUtc datetime2(3) NULL
);
CREATE UNIQUE INDEX UX_Run_Public ON dbo.AnalysisRun(SetKey,ScenarioKey,RuleHash) WHERE Status='PUBLISHED';
CREATE TABLE dbo.TelemetryProfile (
    ProfileKey int IDENTITY PRIMARY KEY, TelemetryVersion int NOT NULL REFERENCES dbo.SourceVersion,
    StationVersion int NOT NULL REFERENCES dbo.SourceVersion, RuleHash binary(32) NOT NULL,
    CapSeconds int NOT NULL CHECK(CapSeconds IN (300,900,1800)), UNIQUE(TelemetryVersion,StationVersion,RuleHash,CapSeconds)
);
CREATE TABLE dbo.FactStationSnapshot (
    StationVersion int NOT NULL REFERENCES dbo.SourceVersion, StationKey int NOT NULL REFERENCES dbo.DimStation,
    StationCode varchar(100) NOT NULL, StationName nvarchar(512) NOT NULL, AddressText nvarchar(2000) NULL,
    OperatorName nvarchar(512) NULL, StationType nvarchar(100) NULL, OpStatus varchar(60) NOT NULL,
    SuspectCoordinates bit NOT NULL, CellKey int NULL REFERENCES dbo.DimCell, CommuneKey int NULL REFERENCES dbo.DimCommune,
    Lat float NOT NULL CHECK(Lat BETWEEN -90 AND 90), Lng float NOT NULL CHECK(Lng BETWEEN -180 AND 180),
    PRIMARY KEY(StationVersion,StationKey), UNIQUE(StationVersion,StationCode)
);
CREATE TABLE dbo.FactStationHour (
    ProfileKey int NOT NULL REFERENCES dbo.TelemetryProfile, StationKey int NOT NULL REFERENCES dbo.DimStation,
    DateKey date NOT NULL REFERENCES dbo.DimDate, HourKey tinyint NOT NULL REFERENCES dbo.DimHour,
    CommuneKey int NULL REFERENCES dbo.DimCommune, CarSeconds decimal(21,3) NOT NULL CHECK(CarSeconds>=0),
    CoveredSeconds decimal(8,3) NOT NULL CHECK(CoveredSeconds BETWEEN 0 AND 3600),
    SampleCount int NOT NULL CHECK(SampleCount>0), MaxCars int NOT NULL CHECK(MaxCars>=0),
    PRIMARY KEY(ProfileKey,StationKey,DateKey,HourKey)
);
CREATE INDEX IX_Hour_Local ON dbo.FactStationHour(ProfileKey,DateKey,HourKey,CommuneKey) INCLUDE(CarSeconds,CoveredSeconds,MaxCars,SampleCount);
CREATE TABLE dbo.FactCellPopulation (
    PopVersion int NOT NULL REFERENCES dbo.SourceVersion, CellKey int NOT NULL REFERENCES dbo.DimCell,
    Population float NOT NULL CHECK(Population>=0), PRIMARY KEY(PopVersion,CellKey)
);
CREATE TABLE dbo.FactCellRoad (
    RoadVersion int NOT NULL REFERENCES dbo.SourceVersion, CellKey int NOT NULL REFERENCES dbo.DimCell,
    RoadClass varchar(12) NOT NULL REFERENCES dbo.DimRoadClass, LengthM float NOT NULL CHECK(LengthM>=0),
    PRIMARY KEY(RoadVersion,CellKey,RoadClass)
);
CREATE TABLE dbo.FactCellCoverage (
    RunKey bigint NOT NULL REFERENCES dbo.AnalysisRun, CellKey int NOT NULL REFERENCES dbo.DimCell,
    CommuneKey int NOT NULL REFERENCES dbo.DimCommune, IsCovered bit NOT NULL,
    PopulationAllocated float NULL CHECK(PopulationAllocated>=0),
    CoveredPopulation AS (CASE WHEN PopulationAllocated IS NULL OR IsCovered=1 THEN PopulationAllocated ELSE 0 END),
    UncoveredPopulation AS (CASE WHEN PopulationAllocated IS NULL OR IsCovered=0 THEN PopulationAllocated ELSE 0 END),
    PRIMARY KEY(RunKey,CellKey,CommuneKey)
);
CREATE INDEX IX_Coverage_Commune ON dbo.FactCellCoverage(RunKey,CommuneKey) INCLUDE(CellKey,PopulationAllocated,IsCovered);
CREATE TABLE dbo.FactCandidateCellGain (
    RunKey bigint NOT NULL, CandidateKey int NOT NULL REFERENCES dbo.DimCandidate,
    CellKey int NOT NULL, CommuneKey int NOT NULL, PRIMARY KEY(RunKey,CandidateKey,CellKey,CommuneKey),
    FOREIGN KEY(RunKey,CellKey,CommuneKey) REFERENCES dbo.FactCellCoverage(RunKey,CellKey,CommuneKey)
);
COMMIT;
GO
