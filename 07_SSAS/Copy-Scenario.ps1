param([switch]$CheckOnly)
$ErrorActionPreference='Stop'
$info=(& sqllocaldb info MSSQLLocalDB) -join ' '
$pipe=[regex]::Match($info,'np:\\\\\.\\pipe\\LOCALDB#[^\s]+').Value
if(!$pipe){throw 'Start MSSQLLocalDB first.'}
$src=[Data.SqlClient.SqlConnection]::new("Server=$pipe;Database=EVPlanning_DW;Integrated Security=true")
$src.Open()
try {
 $cmd=$src.CreateCommand()
 $cmd.CommandText=[IO.File]::ReadAllText((Join-Path $PSScriptRoot ScenarioSource.sql))
 $cmd.CommandTimeout=600
 $rows=[Data.DataTable]::new()
 $rows.Load($cmd.ExecuteReader())
} finally {$src.Dispose()}
$keys=@($rows.Rows | Group-Object { @($_.ProvinceCode,$_.Baseline,$_.RadiusKm,$_.MethodCode) -join ':' })
if($keys.Count -ne 918 -or $rows.Rows.Count -ne 918){throw 'Unexpected province/scenario/method grain'}
$base=@($rows.Rows | Where-Object {$_.Baseline -eq 'OPERATIONAL_CLEAN' -and $_.RadiusKm -eq 3 -and $_.MethodCode -eq 'B0'})
$known=($base|Measure-Object KnownPopulation -Sum).Sum
$covered=($base|Measure-Object CoveredPopulation -Sum).Sum
if([math]::Abs($known-101298121.42681645) -gt 0.01 -or [math]::Abs($covered-82807086.55998373) -gt 0.01){throw 'Unexpected national totals'}
$ag=@($rows.Rows|Where-Object {$_.CandidateId -eq 'cand-vietnam-09763' -and $_.MethodCode -eq 'P' -and $_.Baseline -eq 'OPERATIONAL_CLEAN' -and $_.RadiusKm -eq 3})
if($ag.Count -ne 1 -or [math]::Abs($ag[0].AdditionalPopulation-24345.33937) -gt 0.001){throw 'Unexpected An Giang scenario'}
Write-Output "SQL verified: rows=$($rows.Rows.Count) known=$known covered=$covered AnGiang=$($ag[0].ProvinceCode)"
if($CheckOnly){return}
$dst=[Data.SqlClient.SqlConnection]::new('Server=.\EVPLAN;Database=master;Integrated Security=true')
$dst.Open()
try {
 $cmd=$dst.CreateCommand()
 $cmd.CommandText="IF DB_ID('EVPlanning_CubeSource') IS NULL CREATE DATABASE EVPlanning_CubeSource"
 [void]$cmd.ExecuteNonQuery()
 $dst.ChangeDatabase('EVPlanning_CubeSource')
 $tx=$dst.BeginTransaction()
 $cmd.Transaction=$tx
 $cmd.CommandText=@'
IF OBJECT_ID('dbo.ScenarioComparison') IS NULL
 CREATE TABLE dbo.ScenarioComparison (
 ProvinceCode varchar(12) NOT NULL, ProvinceName nvarchar(256) NOT NULL,
 Baseline varchar(32) NOT NULL, RadiusKm int NOT NULL, MethodCode varchar(8) NOT NULL,
 CandidateId varchar(100) NULL, ResultStatus varchar(24) NOT NULL,
 KnownPopulation float NULL,CoveredPopulation float NULL,AdditionalPopulation float NULL,
 AfterCoveredPopulation float NULL,PRIMARY KEY (ProvinceCode,Baseline,RadiusKm,MethodCode));
DELETE FROM dbo.ScenarioComparison;
'@
 [void]$cmd.ExecuteNonQuery()
 $bulk=[Data.SqlClient.SqlBulkCopy]::new($dst,[Data.SqlClient.SqlBulkCopyOptions]::CheckConstraints,$tx)
 try {foreach($c in $rows.Columns){[void]$bulk.ColumnMappings.Add($c.ColumnName,$c.ColumnName)};$bulk.DestinationTableName='dbo.ScenarioComparison';$bulk.WriteToServer($rows)} finally {$bulk.Dispose()}
 $cmd.CommandText=@'
IF SUSER_ID('NT SERVICE\MSOLAP$EVPLAN') IS NULL CREATE LOGIN [NT SERVICE\MSOLAP$EVPLAN] FROM WINDOWS;
IF USER_ID('NT SERVICE\MSOLAP$EVPLAN') IS NULL CREATE USER [NT SERVICE\MSOLAP$EVPLAN] FOR LOGIN [NT SERVICE\MSOLAP$EVPLAN];
GRANT SELECT ON dbo.ScenarioComparison TO [NT SERVICE\MSOLAP$EVPLAN];
'@
 [void]$cmd.ExecuteNonQuery();$tx.Commit()
} finally {$dst.Dispose()}
