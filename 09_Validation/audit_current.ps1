$ErrorActionPreference='Stop'
$info=(& sqllocaldb info MSSQLLocalDB)-join ' '
$pipe=[regex]::Match($info,'np:\\\\\.\\pipe\\LOCALDB#[^\s]+').Value
$sql=[Data.SqlClient.SqlConnection]::new("Server=$pipe;Database=EVPlanning_DW;Integrated Security=true")
$result=[ordered]@{checked=(Get-Date -Format 'yyyy-MM-dd HH:mm:ss');scope='Read-only live SQL audit, frozen source set'}
function Read-Sql($query){
 $cmd=$sql.CreateCommand();$cmd.CommandText=$query;$cmd.CommandTimeout=600
 $r=$cmd.ExecuteReader();$rows=@()
 try{while($r.Read()){$row=[ordered]@{};for($i=0;$i -lt $r.FieldCount;$i++){$v=$r.GetValue($i);$row[$r.GetName($i)]=if($v -is [DBNull]){$null}else{$v}};$rows+=[pscustomobject]$row}}finally{$r.Close()}
 return $rows
}
$sql.Open()
try{
 $result.metadata=Read-Sql "SELECT (SELECT COUNT(*) FROM sys.tables) warehouse_tables,(SELECT COUNT(*) FROM EVPlanning_Staging.sys.tables) staging_tables,(SELECT COUNT(*) FROM sys.views) views,(SELECT COUNT(*) FROM sys.foreign_keys WHERE is_disabled=1 OR is_not_trusted=1) invalid_fk"
 $result.batches=Read-Sql 'SELECT BatchId,Status FROM EVPlanning_Staging.dbo.LoadBatch'
 $result.runs=Read-Sql 'SELECT Status,COUNT(*) n FROM dbo.AnalysisRun GROUP BY Status'
 $result.sources=Read-Sql 'SELECT SourceRole,Vintage FROM dbo.SourceVersion'
 $result.rowcounts=Read-Sql "SELECT t.name,SUM(p.rows) n FROM sys.tables t JOIN sys.partitions p ON t.object_id=p.object_id AND p.index_id IN (0,1) GROUP BY t.name ORDER BY t.name"
 $result.bridge=Read-Sql 'SELECT COUNT_BIG(*) bad_cells FROM (SELECT CellKey FROM dbo.BridgeCellCommune GROUP BY BridgeVersion,CellKey HAVING ABS(SUM(Weight)-1)>0.000001) a'
 $result.coverage=Read-Sql 'SELECT COUNT_BIG(*) invalid_population FROM dbo.FactCellCoverage WHERE PopulationAllocated<0 OR CoveredPopulation<0 OR UncoveredPopulation<0 OR ABS(PopulationAllocated-CoveredPopulation-UncoveredPopulation)>0.00001'
 $result.methods=Read-Sql "SELECT ResultStatus,COUNT(*) n FROM dbo.vMethodComparison GROUP BY ResultStatus"
 $result.reject=Read-Sql 'SELECT COUNT_BIG(*) n FROM EVPlanning_Staging.dbo.RejectRow'
}finally{$sql.Dispose()}
$result|ConvertTo-Json -Depth 8|Set-Content -Encoding UTF8 (Join-Path $PSScriptRoot 'RA_SOAT_HIEN_HANH_SQL.json')
$result|ConvertTo-Json -Depth 8
