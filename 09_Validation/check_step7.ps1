# Run with Windows PowerShell 5.1 while the intended EVPlanning report is open.
# Read-only comparison of the imported model against each saved SQL source query.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$dashboard = Join-Path $PSScriptRoot '../08_Dashboard'
$tablesPath = Join-Path $dashboard 'EVPlanning.SemanticModel/definition/tables'
$pbi = Get-Process PBIDesktop | Where-Object {$_.MainWindowTitle -like '*EVPlanning*'} | Sort-Object StartTime -Descending | Select-Object -First 1
if (!$pbi) { throw 'Open EVPlanning in Power BI Desktop first.' }
$engine = Get-CimInstance Win32_Process -Filter "Name='msmdsrv.exe'" | Where-Object ParentProcessId -eq $pbi.Id | Select-Object -First 1
$port = Get-NetTCPConnection -State Listen -OwningProcess $engine.ProcessId | Select-Object -First 1 -ExpandProperty LocalPort
[void][Reflection.Assembly]::LoadFrom('C:\Program Files\Microsoft SQL Server Management Studio 22\Release\Common7\IDE\Microsoft.AnalysisServices.AdomdClient.dll')
$model = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port")
$sql = New-Object System.Data.Odbc.OdbcConnection('DSN=EVPlanningDW_Local;Trusted_Connection=Yes;')
$keys = @{
 'Hạ tầng'=@('Tỉnh','Trạng thái trạm'); 'Hoạt động'=@('Mã trạm','Ngày','Giờ'); 'Ô bao phủ'=@('Tỉnh','Xã','Ô H3')
 'Nguồn sử dụng'=@('Vai trò'); 'So sánh'=@('Tỉnh','Tập trạm','Bán kính','Mã phương án')
 'Ứng viên'=@('Tỉnh','Tập trạm','Bán kính','Ứng viên'); 'Vị trí trạm'=@('Mã trạm')
 'Địa phương'=@('Tỉnh'); 'Đường vùng thiếu phủ'=@('Tỉnh','Nhóm đường'); 'Bao phủ xã'=@('Mã xã')
}
function Read-Rows($connection, $query) {
 $cmd=$connection.CreateCommand(); $cmd.CommandText=$query; $cmd.CommandTimeout=600
 $reader=$cmd.ExecuteReader(); $result=[Collections.Generic.List[object]]::new()
 $ord=@{};for($i=0;$i -lt $reader.FieldCount;$i++){$ord[$reader.GetName($i)]=$i}
 try { while($reader.Read()) { $a=[object[]]::new($reader.FieldCount); [void]$reader.GetValues($a); $result.Add($a) } }
 finally { $reader.Close(); $cmd.Dispose() }
 return @{rows=$result;ordinals=$ord}
}
function Row-Key($row,$indices) { $s=[Text.StringBuilder]::new(); foreach($i in $indices){$v=[string]$row[$i];[void]$s.Append($v.Length).Append(':').Append($v)};return $s.ToString() }
$checks=[Collections.Generic.List[object]]::new()
try {
 $model.Open(); $sql.Open()
 foreach($file in Get-ChildItem $tablesPath -Filter '*.tmdl') {
  $t=Get-Content $file.FullName -Raw -Encoding UTF8
  $name=$file.BaseName
  $cols=@([regex]::Matches($t,'(?m)^\tcolumn (.+)\r?\n([\s\S]*?)(?=^\t(?:column|partition|measure|annotation) |\z)') | ForEach-Object {
   [pscustomobject]@{name=$_.Groups[1].Value.Trim().Trim("'"); source=[regex]::Match($_.Groups[2].Value,'sourceColumn: (.+)').Groups[1].Value.Trim(); type=[regex]::Match($_.Groups[2].Value,'dataType: (.+)').Groups[1].Value.Trim()}
  })
  $m=[regex]::Match($t,'Odbc.Query\("(?:[^"]|"")*", "((?:[^"]|"")*)"')
  if(!$m.Success){throw "No saved SQL source for $name"}
  $query=$m.Groups[1].Value.Replace('""','"').Replace('#(lf)',"`n").Replace('#(cr)',"`r").Replace('#(tab)',"`t")
  Write-Output "Checking $name"
  $sourceResult=Read-Rows $sql $query
  $source=$sourceResult.rows; $ord=$sourceResult.ordinals
  $select=($cols | ForEach-Object {'"'+$_.source+'", '+"'"+$name.Replace("'","''")+"'["+$_.name.Replace(']',']]')+']'}) -join ', '
  $actualResult=Read-Rows $model ('EVALUATE SELECTCOLUMNS(' + "'"+$name.Replace("'","''")+"', "+$select+')')
  $actual=$actualResult.rows
  $indices=@($keys[$name] | ForEach-Object {$key=$_; for($i=0;$i -lt $cols.Count;$i++){if($cols[$i].name -eq $key){$i}}})
  if(!$indices.Count){throw "No grain key for $name"}
  $index=@{};$duplicates=0
  foreach($r in $source){$mapped=[object[]]::new($cols.Count);for($j=0;$j -lt $cols.Count;$j++){$mapped[$j]=$r[$ord[$cols[$j].source]]};$key=Row-Key $mapped $indices;if($index.ContainsKey($key)){$duplicates++};$index[$key]=$mapped}
  $seen=@{};$errors=0;$maxDiff=0.0;$examples=[Collections.Generic.List[object]]::new()
  foreach($r in $actual){
   $key=Row-Key $r $indices
   if($seen.ContainsKey($key)){$duplicates++};$seen[$key]=$true
   if(!$index.ContainsKey($key)){$errors++;continue}
   $s=$index[$key]
   for($i=0;$i -lt $cols.Count;$i++){
    $a=$r[$i];$b=$s[$i];$an=$a -is [DBNull] -or $null -eq $a;$bn=$b -is [DBNull] -or $null -eq $b
    if($an -or $bn){if($an -ne $bn){$errors++};continue}
    if($cols[$i].type -in @('double','int64','decimal')){
     $diff=[Math]::Abs([double]$a-[double]$b);$maxDiff=[Math]::Max($maxDiff,$diff)
     if($diff -gt [Math]::Max(0.00001,[Math]::Abs([double]$b)*1e-10)){$errors++}
    } elseif([string]$a -cne [string]$b){$errors++;if($examples.Count -lt 20){$examples.Add(@{key=$key;column=$cols[$i].name;model=[string]$a;sql=[string]$b})}}
   }
  }
  $ok=$source.Count -eq $actual.Count -and $errors -eq 0 -and $duplicates -eq 0
  $checks.Add([pscustomobject]@{table=$name;sqlRows=$source.Count;modelRows=$actual.Count;differentValues=$errors;duplicateKeys=$duplicates;maxNumericDifference=$maxDiff;passed=$ok;examples=@($examples.ToArray())})
  @{complete=$false;tables=@($checks.ToArray())} | ConvertTo-Json -Depth 10 | Set-Content (Join-Path $PSScriptRoot 'BUOC_7_DOI_SOAT_MO_HINH.json') -Encoding UTF8
  Write-Output "$name : SQL=$($source.Count), model=$($actual.Count), mismatches=$errors, duplicates=$duplicates"
 }
 $evidence=[ordered]@{checkedAtUtc=[DateTime]::UtcNow.ToString('o');powerBiProcess=$pbi.Id;scope='Saved SQL queries versus imported values, all report tables. Does not certify UI behavior or official course requirements.';tables=@($checks.ToArray())}
 $evidence | ConvertTo-Json -Depth 10 | Set-Content (Join-Path $PSScriptRoot 'BUOC_7_DOI_SOAT_MO_HINH.json') -Encoding UTF8
 if(@($checks | Where-Object {-not $_.passed}).Count){throw 'Some comparisons failed. See evidence JSON.'}
} finally { $model.Close(); $sql.Close() }
