:ON ERROR EXIT
USE EVPlanning_Staging;
GO
SET XACT_ABORT ON;
BEGIN TRANSACTION;
CREATE TABLE dbo.LoadBatch (
    BatchId bigint IDENTITY PRIMARY KEY, ManifestHash binary(32) NOT NULL,
    StartedUtc datetime2(3) NOT NULL DEFAULT SYSUTCDATETIME(),
    FinishedUtc datetime2(3) NULL, Status varchar(12) NOT NULL CHECK(Status IN ('LOADING','READY','FAILED'))
);
CREATE TABLE dbo.SourceFile (
    FileId int IDENTITY PRIMARY KEY, BatchId bigint NOT NULL REFERENCES dbo.LoadBatch,
    RelativePath nvarchar(400) NOT NULL, MemberPath nvarchar(400) NOT NULL DEFAULT N'',
    FileHash binary(32) NOT NULL, ExpectedRows bigint NULL, LoadedRows bigint NULL,
    UNIQUE(BatchId, RelativePath, MemberPath)
);
CREATE TABLE dbo.LoadStep (
    StepId bigint IDENTITY PRIMARY KEY, BatchId bigint NOT NULL REFERENCES dbo.LoadBatch,
    StepName varchar(64) NOT NULL, StartedUtc datetime2(3) NOT NULL DEFAULT SYSUTCDATETIME(),
    FinishedUtc datetime2(3) NULL, InputRows bigint NULL, OutputRows bigint NULL,
    RejectedRows bigint NULL, Status varchar(12) NOT NULL CHECK(Status IN ('RUNNING','OK','FAILED')),
    Message nvarchar(2000) NULL
);
CREATE TABLE dbo.RejectRow (
    RejectId bigint IDENTITY PRIMARY KEY, FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NULL, StageName varchar(64) NOT NULL, Reason nvarchar(1000) NOT NULL, RawRecord nvarchar(max) NULL
);
CREATE TABLE dbo.Station (
    FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NOT NULL,
    station_id varchar(100) NULL,
    station_code varchar(100) NULL,
    name nvarchar(512) NULL,
    address nvarchar(2000) NULL,
    operator nvarchar(512) NULL,
    station_type nvarchar(100) NULL,
    lat float NULL,
    lng float NULL,
    h3_r8 char(15) NULL,
    admin_l1_code varchar(12) NULL,
    commune_code varchar(12) NULL,
    vehicle_class varchar(40) NULL,
    access varchar(40) NULL,
    is_operational bit NULL,
    is_primary bit NULL,
    coord_resolved bit NULL,
    op_status varchar(60) NULL,
    quality_flags nvarchar(max) NULL,
    PRIMARY KEY(FileId, RowNumber)
);
CREATE TABLE dbo.Observation (
    FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NOT NULL,
    station_code varchar(100) NULL,
    timestamp_ms bigint NULL,
    n_cars_charging int NULL,
    PRIMARY KEY(FileId, RowNumber)
);
CREATE TABLE dbo.Population (
    FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NOT NULL,
    h3_r8 char(15) NULL,
    pop float NULL,
    PRIMARY KEY(FileId, RowNumber)
);
CREATE TABLE dbo.Commune (
    FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NOT NULL,
    maxa varchar(12) NULL,
    tenxa nvarchar(256) NULL,
    matinh varchar(12) NULL,
    tentinh nvarchar(256) NULL,
    geom_wkb varbinary(max) NULL,
    PRIMARY KEY(FileId, RowNumber)
);
CREATE TABLE dbo.CellCommune (
    FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NOT NULL,
    h3_r8 char(15) NULL,
    commune_code varchar(12) NULL,
    w float NULL,
    PRIMARY KEY(FileId, RowNumber)
);
CREATE TABLE dbo.Road (
    FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NOT NULL,
    h3_r8 char(15) NULL,
    m_MOTORWAY float NULL,
    m_TRUNK float NULL,
    m_PRIMARY float NULL,
    m_SECONDARY float NULL,
    m_TERTIARY float NULL,
    m_LOCAL float NULL,
    m_SERVICE float NULL,
    m_TRACK float NULL,
    m_OTHER float NULL,
    PRIMARY KEY(FileId, RowNumber)
);
CREATE TABLE dbo.Candidate (
    FileId int NOT NULL REFERENCES dbo.SourceFile,
    RowNumber bigint NOT NULL,
    candidate_id varchar(100) NULL,
    lat float NULL,
    lng float NULL,
    admin_l1_code varchar(12) NULL,
    anchor_type varchar(100) NULL,
    source_ref nvarchar(512) NULL,
    is_existing bit NULL,
    PRIMARY KEY(FileId, RowNumber)
);
CREATE INDEX IX_Observation_StationTime ON dbo.Observation(station_code,timestamp_ms) INCLUDE(n_cars_charging);
COMMIT;
GO
