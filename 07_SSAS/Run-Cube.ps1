# Windows PowerShell 5.1, run as the Windows user registered by SQL Setup.
$ErrorActionPreference='Stop'
& (Join-Path $PSScriptRoot 'Copy-Scenario.ps1')
$lib='C:\Program Files\Microsoft SQL Server Management Studio 22\Release\Common7\IDE'
foreach($dll in 'Microsoft.AnalysisServices.Core.dll','Microsoft.AnalysisServices.dll','Microsoft.AnalysisServices.AdomdClient.dll'){[void][Reflection.Assembly]::LoadFrom((Join-Path $lib $dll))}
$svc=Get-CimInstance Win32_Service -Filter 'Name="MSOLAP$EVPLAN"'
if(!$svc -or !$svc.ProcessId){throw 'Start the EVPLAN multidimensional service.'}
$port=Get-NetTCPConnection -OwningProcess $svc.ProcessId -State Listen | Where-Object LocalPort -ne 0 | Select-Object -First 1 -ExpandProperty LocalPort
$endpoint="localhost:$port"
$server=[Microsoft.AnalysisServices.Server]::new()
$server.Connect($endpoint)
try {
 if($server.ServerMode -ne 'Multidimensional'){throw 'EVPLAN is not multidimensional'}
 $id='EVPlanning_OLAP'
 if(!$server.Databases.Contains($id)){
  $xml=[xml][IO.File]::ReadAllText((Join-Path $PSScriptRoot 'EVPlanning_OLAP.xmla'))
  $result=$server.Execute($xml.DocumentElement.OuterXml)
  foreach($r in $result){foreach($m in $r.Messages){if($m -is [Microsoft.AnalysisServices.XmlaError]){throw $m.Description}}}
  $server.Refresh()
 }
 $db=$server.Databases.FindByName($id)
 if(!$db -or !$db.Cubes.Contains('Planning')){throw 'Expected Planning cube not found'}
 $db.Process([Microsoft.AnalysisServices.ProcessType]::ProcessFull)
} finally {$server.Disconnect()}
$conn=[Microsoft.AnalysisServices.AdomdClient.AdomdConnection]::new("Data Source=$endpoint;Initial Catalog=EVPlanning_OLAP")
$sql=[Data.SqlClient.SqlConnection]::new('Server=.\EVPLAN;Database=EVPlanning_CubeSource;Integrated Security=true')
$log=@()
try{
 $conn.Open();$sql.Open()
 $cases=@(
 @('01_National','SUM(KnownPopulation),SUM(CoveredPopulation),SUM(KnownPopulation)-SUM(CoveredPopulation),SUM(AdditionalPopulation),SUM(AfterCoveredPopulation)/NULLIF(SUM(KnownPopulation),0)',"RadiusKm=3 AND MethodCode='B0'",''),
 @('02_AnGiang_Methods','KnownPopulation,CoveredPopulation,KnownPopulation-CoveredPopulation,AdditionalPopulation,AfterCoveredPopulation/NULLIF(KnownPopulation,0)',"RadiusKm=3 AND ProvinceCode='91'",'ORDER BY MethodCode'),
 @('03_AnGiang_Radius','KnownPopulation,CoveredPopulation,KnownPopulation-CoveredPopulation,AdditionalPopulation,AfterCoveredPopulation/NULLIF(KnownPopulation,0)',"ProvinceCode='91' AND MethodCode='P'",'ORDER BY RadiusKm'))
 foreach($case in $cases){
  $name,$cols,$filter,$order=$case
  $cmd=$conn.CreateCommand();$cmd.CommandText=[IO.File]::ReadAllText((Join-Path $PSScriptRoot "MDX/$name.mdx"));$cs=$cmd.ExecuteCellSet()
  $cmd2=$sql.CreateCommand();$cmd2.CommandText="SELECT $cols FROM dbo.ScenarioComparison WHERE Baseline='OPERATIONAL_CLEAN' AND $filter $order"
  $reader=$cmd2.ExecuteReader()
  $i=0
  try {while($reader.Read()){for($j=0;$j -lt $reader.FieldCount;$j++){
   $expected=$reader.GetValue($j);$actual=$cs.Cells[$i].Value
   if($expected -is [DBNull]){if($null -ne $actual){throw "$name cell $i expected empty"}}
   elseif($null -eq $actual -or [math]::Abs([double]$actual-[double]$expected) -gt $(if($j -eq 4){1e-9}else{1e-4})){throw "$name cell $i expected $expected got $actual"}
   $log+= [pscustomobject]@{query=$name;cell=$i;sql=$expected;mdx=$actual};$i++
  }}}finally{$reader.Close()}
  if($i -ne $cs.Cells.Count -or $i -ne $(if($name -eq '01_National'){5}else{15})){throw "Unexpected result size: $name"}
 }
 $log|ConvertTo-Json|Set-Content -Encoding UTF8 (Join-Path $PSScriptRoot '../09_Validation/BUOC_7_SSAS_MDX.json')
 'PASS: all 35 MDX cells matched SQL.'
} finally {$sql.Dispose();$conn.Dispose()}
