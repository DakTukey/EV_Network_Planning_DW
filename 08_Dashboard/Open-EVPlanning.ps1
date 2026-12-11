param([switch]$PrepareOnly)
$ErrorActionPreference = 'Stop'
$instance = 'MSSQLLocalDB'
& sqllocaldb start $instance | Out-Null
if ($LASTEXITCODE) { throw 'LocalDB startup failed.' }
$info = (& sqllocaldb info $instance) -join "`n"
$pipe = [regex]::Match($info,'np:\\\\\.\\pipe\\LOCALDB#[^\s]+', 'IgnoreCase').Value
if (!$pipe) { throw 'Cannot determine current LocalDB instance pipe.' }
$name = 'EVPlanningDW_Local'
$props = @("Server=$pipe", 'Database=EVPlanning_DW')
$dsn = Get-OdbcDsn -Name $name -DsnType User -Platform '64-bit' -ErrorAction SilentlyContinue
if ($dsn) {
 if ($dsn.DriverName -ne 'ODBC Driver 17 for SQL Server') { throw 'The report DSN name is already in use by another driver.' }
 Set-OdbcDsn -Name $name -DsnType User -Platform '64-bit' -SetPropertyValue $props
} else {
 Add-OdbcDsn -Name $name -DsnType User -Platform '64-bit' -DriverName 'ODBC Driver 17 for SQL Server' -SetPropertyValue $props
}
if (!$PrepareOnly) { Start-Process -FilePath (Join-Path $PSScriptRoot 'EVPlanning.pbip') }

