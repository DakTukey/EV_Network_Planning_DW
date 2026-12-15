# Open the interactive SSIS designer. The server's DTExec on PATH can lack Execute Process.
param([switch]$CheckOnly, [switch]$Hidden)
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$solution = Join-Path $PSScriptRoot 'EVPlanning_ETL.slnx'
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio\Installer\vswhere.exe'
if (!(Test-Path -LiteralPath $vswhere)) { throw 'Visual Studio Installer (vswhere.exe) is missing.' }
$ide = foreach ($root in (& $vswhere -products '*' -version '[18.0,19.0)' -property installationPath)) {
    $dir = Join-Path $root 'Common7\IDE'
    $ssis = Join-Path $dir 'CommonExtensions\Microsoft\SSIS\170'
    if ((Test-Path -LiteralPath "$dir\devenv.exe") -and
        (Test-Path -LiteralPath "$ssis\Binn\DtsDebugHost.exe") -and
        (Test-Path -LiteralPath "$ssis\Tasks\Microsoft.SqlServer.ExecProcTask.dll")) {
        "$dir\devenv.exe"
        break
    }
}
if (!$ide) { throw 'Install Visual Studio 2026 with Integration Services Projects (SSIS 170).' }

[xml]$package = Get-Content -LiteralPath "$PSScriptRoot\Load_EVPlanning.dtsx" -Raw -Encoding UTF8
$variables = @{}
foreach ($variable in $package.Executable.Variables.Variable) {
    $variables[$variable.ObjectName] = $variable.VariableValue.InnerText
}
if ($variables.ProjectDir -ne $project) {
    throw "Set User::ProjectDir to $project in Load_EVPlanning.dtsx before F5."
}
$python = $variables.PythonExe
if (!$python -or !(Test-Path -LiteralPath $python)) { throw 'Check User::PythonExe in Load_EVPlanning.dtsx.' }
& $python -B -c "import sys; sys.path.insert(0,sys.argv[1]); import load,warehouse,scenarios; print('Python',sys.version.split()[0],'- ETL imports OK')" "$project\04_ETL"
if ($LASTEXITCODE) { throw 'Check Python, pyodbc and the ETL libraries.' }

& sqllocaldb.exe start MSSQLLocalDB
if ($LASTEXITCODE) { throw 'Cannot start MSSQLLocalDB.' }
$connection = New-Object System.Data.SqlClient.SqlConnection 'Server=(localdb)\MSSQLLocalDB;Database=EVPlanning_DW;Integrated Security=True'
try {
    $connection.Open()
    $query = $connection.CreateCommand()
    $query.CommandText = 'SELECT TOP (0) BatchId FROM EVPlanning_Staging.dbo.LoadBatch; SELECT TOP (0) RunKey FROM dbo.AnalysisRun;'
    [void]$query.ExecuteNonQuery()
} finally {
    $connection.Dispose()
}
Write-Host "LocalDB OK. SSIS 170 via $ide"
if (!$CheckOnly) {
    $style = if ($Hidden) { 'Hidden' } else { 'Normal' }
    Start-Process -FilePath $ide -ArgumentList ('"' + $solution + '" /NoSplash') -WindowStyle $style -PassThru
}
