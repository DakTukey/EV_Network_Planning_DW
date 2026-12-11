$ErrorActionPreference='Stop'
$info=(& sqllocaldb info MSSQLLocalDB)-join ' '
$pipe=$info.Substring($info.IndexOf('np:')).Trim()
function Read-Table($server,$database,$query){
 $con=[Data.SqlClient.SqlConnection]::new("Server=$server;Database=$database;Integrated Security=true")
 $con.Open()
 try{$cmd=$con.CreateCommand();$cmd.CommandText=$query;$cmd.CommandTimeout=600;$dt=[Data.DataTable]::new();$dt.Load($cmd.ExecuteReader());return ,$dt}finally{$con.Dispose()}
}
$source=Read-Table $pipe 'EVPlanning_DW' ([IO.File]::ReadAllText((Join-Path $PSScriptRoot '../07_SSAS/ScenarioSource.sql')))
$target=Read-Table '.\EVPLAN' 'EVPlanning_CubeSource' 'SELECT * FROM dbo.ScenarioComparison'
$index=@{}
foreach($r in $target.Rows){
 $key=@($r.ProvinceCode,$r.Baseline,$r.RadiusKm,$r.MethodCode)-join '|'
 if($index.ContainsKey($key)){throw 'Duplicate target key'}
 $index[$key]=$r
}
if($source.Rows.Count -ne 918 -or $target.Rows.Count -ne 918){throw 'Unexpected rows'}
$diff=0
foreach($r in $source.Rows){
 $key=@($r.ProvinceCode,$r.Baseline,$r.RadiusKm,$r.MethodCode)-join '|'
 $other=$index[$key]
 if(!$other){throw "Missing $key"}
 foreach($col in $source.Columns){
  $a=$r[$col.ColumnName];$b=$other[$col.ColumnName]
  if($a -is [DBNull] -or $b -is [DBNull]){if(($a -is [DBNull]) -ne ($b -is [DBNull])){$diff++}}
  elseif($a -is [double]){if([math]::Abs($a-$b) -gt 0.0001){$diff++}}
  elseif([string]$a -cne [string]$b){$diff++}
 }
}
$file=Join-Path $PSScriptRoot 'RA_SOAT_HIEN_HANH_SQL.json'
$proof=Get-Content $file -Raw|ConvertFrom-Json
$proof|Add-Member NoteProperty cube_source ([pscustomobject]@{rows=$source.Rows.Count;column_mismatches=$diff}) -Force
$proof|ConvertTo-Json -Depth 8|Set-Content $file -Encoding utf8
"Warehouse vs CubeSource rows=$($source.Rows.Count) mismatches=$diff"
if($diff){throw 'CubeSource differs from warehouse'}
