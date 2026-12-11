$code=@'
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$pbi=Get-Process PBIDesktop | Where-Object {$_.MainWindowTitle -like '*EVPlanning*'} | Sort-Object StartTime -Descending | Select-Object -First 1
if(!$pbi){throw 'No EVPlanning window'}
$engine=Get-CimInstance Win32_Process -Filter "Name='msmdsrv.exe'" | Where-Object ParentProcessId -eq $pbi.Id | Select-Object -First 1
if(!$engine){throw 'No linked model engine'}
$port=Get-NetTCPConnection -State Listen -OwningProcess $engine.ProcessId | Select-Object -First 1 -ExpandProperty LocalPort
$dll='C:\Program Files\Microsoft SQL Server Management Studio 22\Release\Common7\IDE\Microsoft.AnalysisServices.AdomdClient.dll'
$asm=[System.Reflection.Assembly]::LoadFrom($dll)
$conn=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$port")
$conn.Open()
function Read-Dax($sql){
 $cmd=$conn.CreateCommand();$cmd.CommandText=$sql
 $reader=$cmd.ExecuteReader()
 while($reader.Read()){ $vals=for($i=0;$i -lt $reader.FieldCount;$i++){$reader.GetName($i)+'='+[string]$reader.GetValue($i)};Write-Output ($vals -join ' | ') }
 $reader.Close()
}
Read-Dax 'EVALUATE ROW("Stations", [Số trạm], "Samples", [Số mẫu quan sát], "Mean", [Xe đang sạc bình quân], "Dates", DISTINCTCOUNT(''Hoạt động''[Ngày]), "Hours", DISTINCTCOUNT(''Hoạt động''[Giờ]), "AmbiguousComparisonBlank", ISBLANK([Tăng thêm theo phương án]), "AmbiguousRoadBlank", ISBLANK([Chiều dài đường (km)]), "AmbiguousCandidateBlank", ISBLANK([Phủ thêm]))'
Read-Dax 'EVALUATE SELECTCOLUMNS(FILTER(''So sánh'', ''So sánh''[Tỉnh]="Tỉnh An Giang" && ''So sánh''[Tập trạm]="OPERATIONAL_CLEAN"), "Radius", [Bán kính], "Method",[Mã phương án],"Candidate",[Ứng viên],"Known",[Dân số đã biết],"Covered",[Đã bao phủ],"Gain",[Tăng thêm],"Rate",[Tỷ lệ sau]) ORDER BY [Radius], [Method]'
Read-Dax 'EVALUATE ROW("CandidateReachableMismatch",COUNTROWS(FILTER(''Ứng viên'',NOT ISBLANK([Dân số quanh điểm]) && ABS([Dân số quanh điểm]-[Dân số tăng thêm]-[Dân số trùng])>0.00001)),"AfterRateMismatch",COUNTROWS(FILTER(''So sánh'',[Dân số đã biết]>0 && ABS([Tỷ lệ sau]-DIVIDE([Đã bao phủ]+[Tăng thêm],[Dân số đã biết]))>0.000000001)))'
Read-Dax 'EVALUATE ROW("CommuneProvinceMismatch",SUMX(VALUES(''So sánh''[Tỉnh]),VAR p=''So sánh''[Tỉnh] VAR a=CALCULATE([Dân số ngoài bán kính]) VAR b=CALCULATE([Dân cư ngoài 3 km],TREATAS({p},''Địa phương''[Tỉnh])) RETURN IF(ABS(a-b)>0.00001,1,0)))'
Read-Dax 'EVALUATE ROW("AnGiangRoadKm",CALCULATE([Chiều dài đường (km)],TREATAS({"Tỉnh An Giang"},''Địa phương''[Tỉnh])),"AnGiangMissingRoadCells",CALCULATE([Số ô thiếu đường],TREATAS({"Tỉnh An Giang"},''Địa phương''[Tỉnh])),"AnGiangUnknownCellCommuneRows",CALCULATE([Ô dân số chưa xác định],TREATAS({"Tỉnh An Giang"},''Địa phương''[Tỉnh])))'

Read-Dax 'EVALUATE ROW("CandidateReachableMismatch",COALESCE(COUNTROWS(FILTER(''Ứng viên'',NOT ISBLANK([Dân số quanh điểm]) && ABS([Dân số quanh điểm]-[Dân số tăng thêm]-[Dân số trùng])>0.00001)),0),"AfterRateMismatch",COALESCE(COUNTROWS(FILTER(''So sánh'',[Dân số đã biết]>0 && ABS([Tỷ lệ sau]-DIVIDE([Đã bao phủ]+[Tăng thêm],[Dân số đã biết]))>0.000000001)),0))'
Read-Dax 'EVALUATE ROW("WrongRankChoices",COALESCE(COUNTROWS(FILTER(''So sánh'',VAR p=[Tỉnh] VAR b=[Tập trạm] VAR r=[Bán kính] VAR c=[Ứng viên] VAR m=[Mã phương án] VAR k=IF(m="B1",LOOKUPVALUE(''Ứng viên''[Hạng B1],''Ứng viên''[Tỉnh],p,''Ứng viên''[Tập trạm],b,''Ứng viên''[Bán kính],r,''Ứng viên''[Ứng viên],c),LOOKUPVALUE(''Ứng viên''[Hạng P],''Ứng viên''[Tỉnh],p,''Ứng viên''[Tập trạm],b,''Ứng viên''[Bán kính],r,''Ứng viên''[Ứng viên],c)) RETURN m<>"B0" && NOT ISBLANK(c) && k<>1)),0))'

$conn.Close()
'@
$encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($code))
powershell.exe -NoProfile -NonInteractive -EncodedCommand $encoded | Tee-Object -FilePath (Join-Path $PSScriptRoot 'BUOC_7_KIEM_TRA_DAX.txt')
