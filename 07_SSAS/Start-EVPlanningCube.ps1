# Windows PowerShell 5.1, x64. This entry point is for the local student machine.
$ErrorActionPreference='Stop'
$media='D:\Programs\SQLServer2025\StdDev_ENU'
$services=@(Get-Service -Name 'MSSQL$EVPLAN','MSOLAP$EVPLAN' -ErrorAction SilentlyContinue)
if($services.Count -eq 1){throw 'EVPLAN is partially installed. Use SQL Server Setup to add the missing SQL Engine or Analysis Services feature.'}
if(!$services.Count){
 $setup=Join-Path $media SETUP.EXE
 if((Get-AuthenticodeSignature $setup).Status -ne 'Valid'){throw 'SQL Setup signature check failed.'}
 $user=[Security.Principal.WindowsIdentity]::GetCurrent().Name
 $opts='/QS /ACTION=Install /FEATURES=SQLENGINE,AS /INSTANCENAME=EVPLAN /ASSERVERMODE=MULTIDIMENSIONAL /ASSVCACCOUNT="NT Service\MSOLAP$EVPLAN" /SQLSVCACCOUNT="NT Service\MSSQL$EVPLAN" /TCPENABLED=0 /NPENABLED=0 /UpdateEnabled=False /IACCEPTSQLSERVERLICENSETERMS /SQLSYSADMINACCOUNTS="{0}" /ASSYSADMINACCOUNTS="{0}"' -f $user
 $p=Start-Process -Verb RunAs -FilePath $setup -ArgumentList $opts -Wait -PassThru
 if($p.ExitCode -eq 3010){throw 'SQL Server requests a reboot. Restart Windows then rerun this launcher.'}
 if($p.ExitCode -ne 0){throw "SQL Setup failed ($($p.ExitCode)). See SQL Server/170/Setup Bootstrap/Log/Summary.txt"}
}
if(![Type]::GetTypeFromProgID('MSOLEDBSQL19')){
 $msi=Join-Path $media '1033_ENU_LP\x64\Setup\oledb\190\x64\MSOLEDBSQL.MSI'
 if((Get-AuthenticodeSignature $msi).Status -ne 'Valid'){throw 'OLE DB installer signature check failed.'}
 $p=Start-Process -Verb RunAs -FilePath 'msiexec.exe' -ArgumentList ('/i "{0}" /passive IACCEPTMSOLEDBSQLLICENSETERMS=YES /norestart' -f $msi) -Wait -PassThru
 if($p.ExitCode -ne 0){throw "OLE DB Setup returned $($p.ExitCode). For 3010, restart Windows then rerun."}
}
& sqllocaldb start MSSQLLocalDB
if($LASTEXITCODE){throw 'LocalDB startup failed'}
& (Join-Path $PSScriptRoot 'Run-Cube.ps1')
