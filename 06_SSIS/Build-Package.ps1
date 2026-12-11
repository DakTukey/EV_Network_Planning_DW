# Run with Windows PowerShell 5.1 and the installed SQL Server 2016 SSIS runtime.
param([string]$ProjectDir=(Split-Path -Parent $PSScriptRoot),[string]$PythonExe=(Get-Command python -ErrorAction Stop).Source)
$ErrorActionPreference='Stop'
$dll=Get-ChildItem "$env:windir/Microsoft.NET/assembly/GAC_MSIL/Microsoft.SqlServer.ManagedDTS/v4.0_13*/Microsoft.SqlServer.ManagedDTS.dll" | Select-Object -First 1
Add-Type -Path $dll.FullName
$p=New-Object Microsoft.SqlServer.Dts.Runtime.Package
$p.Name='Load_EVPlanning'
$p.ProtectionLevel='DontSaveSensitive'
$null=$p.Variables.Add('ProjectDir',$false,'User',$ProjectDir)
$null=$p.Variables.Add('PythonExe',$false,'User',$PythonExe)
$trace=$p.Connections.Add('FILE')
$trace.Name='SSIS execution trace'
$trace.ConnectionString=Join-Path $ProjectDir '09_Validation/BUOC_6_PACKAGE.log'
$trace.Properties['FileUsageType'].SetValue($trace,1)
$trace.SetExpression('ConnectionString','@[User::ProjectDir] + "\\09_Validation\\BUOC_6_PACKAGE.log"')
$runtime=New-Object Microsoft.SqlServer.Dts.Runtime.Application
$provider=$runtime.LogProviderInfos | Where-Object Name -match 'Text files' | Select-Object -First 1
$logger=$p.LogProviders.Add($provider.CreationName)
$logger.ConfigString=$trace.Name
$null=$p.LoggingOptions.SelectedLogProviders.Add($logger)
$p.LoggingOptions.EventFilterKind='Inclusion'
$p.LoggingOptions.EventFilter=[string[]]@('OnError','OnWarning','OnPreExecute','OnPostExecute','OnTaskFailed','PackageEnd')
$p.LoggingMode='Enabled'
foreach($database in @('EVPlanning_Staging','EVPlanning_DW')){
    $cm=$p.Connections.Add('ADO.NET:System.Data.SqlClient.SqlConnection, System.Data, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089')
    $cm.Name=$database
    $cm.ConnectionString="Data Source=(localdb)\MSSQLLocalDB;Initial Catalog=$database;Integrated Security=SSPI"
}
$previous=$p.Executables.Add('STOCK:SQLTask')
$previous.Name='Check staging connection and tables'
$previous.Properties['Connection'].SetValue($previous,$p.Connections['EVPlanning_Staging'].ID)
$previous.Properties['SqlStatementSource'].SetValue($previous,"IF OBJECT_ID('dbo.SourceFile') IS NULL OR OBJECT_ID('dbo.Observation') IS NULL THROW 51020,'Incomplete staging schema',1;")
foreach($phase in @('pilot','stage','foundation','coverage','verify')){
    $task=$p.Executables.Add('STOCK:ExecuteProcessTask')
    $task.Name=@{pilot='01 Verify population sample';stage='02 Load seven sources';foundation='03 Load dimensions and base facts';coverage='04 Compute and publish scenarios';verify='05 Reconcile reporting views'}[$phase]
    $task.Properties['Executable'].SetValue($task,$PythonExe)
    $task.SetExpression('Executable','@[User::PythonExe]')
    $task.Properties['Arguments'].SetValue($task,('-u "'+$ProjectDir+'\04_ETL\load.py" '+$phase))
    $task.SetExpression('Arguments',('"-u \"" + @[User::ProjectDir] + "\\04_ETL\\load.py\" '+$phase+'"'))
    $task.Properties['FailTaskIfReturnCodeIsNotSuccessValue'].SetValue($task,$true)
    if($previous){$null=$p.PrecedenceConstraints.Add($previous,$task)}
    $previous=$task
    if($phase -eq 'stage'){
        $null=$p.Variables.Add('UnallocatedCells',$false,'User',[int]0)
        $audit=$p.Executables.Add('STOCK:PipelineTask')
        $audit.Name='Count population cells outside commune allocation'
        $wrap=Get-ChildItem "$env:windir/Microsoft.NET/assembly/GAC_MSIL/Microsoft.SqlServer.DTSPipelineWrap/v4.0_13*/*.dll" | Select-Object -First 1
        $rt=Get-ChildItem "$env:windir/Microsoft.NET/assembly/GAC_64/Microsoft.SqlServer.DTSRuntimeWrap/v4.0_13*/*.dll" | Select-Object -First 1
        Add-Type -Path $wrap.FullName
        Add-Type -Path $rt.FullName
        Add-Type -ReferencedAssemblies @($dll.FullName,$wrap.FullName,$rt.FullName,'System.dll','System.Data.dll') -TypeDefinition @'
using Microsoft.SqlServer.Dts.Runtime;
using Microsoft.SqlServer.Dts.Pipeline.Wrapper;
public static class PopulationAudit {
  public static void Configure(TaskHost host, ConnectionManager cm, string sourceClass) {
    MainPipe pipe = (MainPipe)host.InnerObject;
    var src = pipe.ComponentMetaDataCollection.New();
    src.ComponentClassID = sourceClass;
    var design = src.Instantiate();
    design.ProvideComponentProperties();
    src.Name = "Population cells with no commune weight";
    src.RuntimeConnectionCollection[0].ConnectionManagerID = cm.ID;
    src.RuntimeConnectionCollection[0].ConnectionManager = DtsConvert.GetExtendedInterface(cm);
    design.SetComponentProperty("SqlCommand", @"WITH currentBatch AS (SELECT MAX(BatchId) id FROM dbo.LoadBatch WHERE Status='READY')
      SELECT p.h3_r8 FROM dbo.Population p JOIN dbo.SourceFile f ON p.FileId=f.FileId JOIN currentBatch b ON b.id=f.BatchId
      WHERE NOT EXISTS(SELECT 1 FROM dbo.CellCommune w JOIN dbo.SourceFile wf ON wf.FileId=w.FileId WHERE wf.BatchId=f.BatchId AND w.h3_r8=p.h3_r8)");
    design.AcquireConnections(null);
    try { design.ReinitializeMetaData(); } finally { design.ReleaseConnections(); }
    var count = pipe.ComponentMetaDataCollection.New();
    count.ComponentClassID = "DTSTransform.RowCount.5";
    var countDesign = count.Instantiate();
    countDesign.ProvideComponentProperties();
    count.Name = "Count unallocated H3 cells";
    countDesign.SetComponentProperty("VariableName","User::UnallocatedCells");
    pipe.PathCollection.New().AttachPathAndPropagateNotifications(src.OutputCollection[0],count.InputCollection[0]);
  }
}
'@
        $application=New-Object Microsoft.SqlServer.Dts.Runtime.Application
        $sourceClass=($application.PipelineComponentInfos | Where-Object Name -eq 'ADO NET Source').CreationName
        [PopulationAudit]::Configure($audit,$p.Connections['EVPlanning_Staging'],$sourceClass)
        $null=$p.PrecedenceConstraints.Add($previous,$audit)
        $gate=$p.Executables.Add('STOCK:SQLTask')
        $gate.Name='Verify 234 unallocated cells in source snapshot'
        $gate.Properties['Connection'].SetValue($gate,$p.Connections['EVPlanning_Staging'].ID)
        $gate.SetExpression('SqlStatementSource','"IF " + (DT_WSTR,10)@[User::UnallocatedCells] + " <> 234 THROW 51022,''Population allocation mismatch'',1;"')
        $null=$p.PrecedenceConstraints.Add($audit,$gate)
        $previous=$gate
    }
}
$app=New-Object Microsoft.SqlServer.Dts.Runtime.Application
$last=$p.Executables.Add('STOCK:SQLTask')
$last.Name='Confirm published runs in the warehouse'
$last.Properties['Connection'].SetValue($last,$p.Connections['EVPlanning_DW'].ID)
$last.Properties['SqlStatementSource'].SetValue($last,"IF NOT EXISTS(SELECT 1 FROM dbo.AnalysisRun WHERE Status='PUBLISHED' GROUP BY SetKey,RuleHash HAVING COUNT(DISTINCT ScenarioKey)=9) THROW 51021,'Missing published scenarios',1;")
$null=$p.PrecedenceConstraints.Add($previous,$last)
$app.SaveToXml((Join-Path $PSScriptRoot 'Load_EVPlanning.dtsx'),$p,$null)
$projectPath=Join-Path $PSScriptRoot 'EVPlanning_ETL.dtproj'
if(Test-Path -LiteralPath $projectPath){
    [xml]$project=Get-Content -Raw -LiteralPath $projectPath
    $ns=New-Object Xml.XmlNamespaceManager $project.NameTable
    $ns.AddNamespace('s','www.microsoft.com/SqlServer/SSIS')
    $meta=$project.SelectSingleNode('//s:PackageMetaData/s:Properties',$ns)
    $meta.SelectSingleNode("s:Property[@s:Name='ID']",$ns).InnerText=$p.ID
    $meta.SelectSingleNode("s:Property[@s:Name='VersionGUID']",$ns).InnerText=$p.VersionGUID
    $project.Save($projectPath)
}

