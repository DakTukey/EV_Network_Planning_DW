# Run in Windows PowerShell 5.1. Build a deployable, create-only XMLA file.
param([string]$Provider='MSOLEDBSQL19')
$ErrorActionPreference='Stop'
$lib='C:\Program Files\Microsoft SQL Server Management Studio 22\Release\Common7\IDE'
foreach($dll in 'Microsoft.AnalysisServices.Core.dll','Microsoft.AnalysisServices.dll'){[void][Reflection.Assembly]::LoadFrom((Join-Path $lib $dll))}
$db=[Microsoft.AnalysisServices.Database]::new('EVPlanning_OLAP')
$source=$db.DataSources.Add('CubeSource')
$source.ConnectionString="Provider=$Provider;Data Source=.\EVPLAN;Initial Catalog=EVPlanning_CubeSource;Integrated Security=SSPI;Trust Server Certificate=True;"
$source.ImpersonationInfo=[Microsoft.AnalysisServices.ImpersonationInfo]::new([Microsoft.AnalysisServices.ImpersonationMode]::ImpersonateServiceAccount)
$dsv=$db.DataSourceViews.Add('Planning')
$dsv.DataSourceID=$source.ID
$schema=[Data.DataSet]::new('Planning')
$table=$schema.Tables.Add('dbo_ScenarioComparison')
$table.ExtendedProperties['DbSchemaName']='dbo'
$table.ExtendedProperties['DbTableName']='ScenarioComparison'
foreach($col in 'ProvinceCode','ProvinceName','Baseline','RadiusKm','MethodCode','KnownPopulation','CoveredPopulation','AdditionalPopulation','AfterCoveredPopulation'){
 $type=if($col -eq 'RadiusKm'){[int]}elseif($col -like '*Population'){[double]}else{[string]}
 [void]$table.Columns.Add($col,$type)
}
$table.PrimaryKey=[Data.DataColumn[]]@($table.Columns['ProvinceCode'],$table.Columns['Baseline'],$table.Columns['RadiusKm'],$table.Columns['MethodCode'])
$dsv.Schema=$schema
$cube=$db.Cubes.Add('Planning')
$cube.Source=[Microsoft.AnalysisServices.DataSourceViewBinding]::new($dsv.ID)
$group=$cube.MeasureGroups.Add('Scenario comparison')
function Item($column,$type,$length){[Microsoft.AnalysisServices.DataItem]::new($table.TableName,$column,[Data.OleDb.OleDbType]$type,$length)}
foreach($spec in @(
 @('Province','ProvinceCode','WChar',12,''),@('Network','Baseline','WChar',32,'OPERATIONAL_CLEAN'),
 @('Radius','RadiusKm','Integer',0,'3'),@('Method','MethodCode','WChar',8,'B0'))){
 $name,$col,$type,$len,$default=$spec
 $dim=$db.Dimensions.Add($name)
 $dim.Source=[Microsoft.AnalysisServices.DataSourceViewBinding]::new($dsv.ID)
 $key=$dim.Attributes.Add($name)
 $key.Usage='Key'
 [void]$key.KeyColumns.Add((Item $col $type $len))
 if($name -eq 'Province'){$key.NameColumn=Item 'ProvinceName' 'WChar' 256}
 if($default){$key.IsAggregatable=$false;$key.DefaultMember="[$name].[$name].&[$default]"}
 [void]$cube.Dimensions.Add($dim.ID)
 $join=$group.Dimensions.Add($dim.ID)
 $attr=$join.Attributes.Add($key.ID)
 $attr.Type='Granularity'
 [void]$attr.KeyColumns.Add((Item $col $type $len))
}
foreach($col in 'KnownPopulation','CoveredPopulation','AdditionalPopulation','AfterCoveredPopulation'){
 $m=$group.Measures.Add($col)
 $m.AggregateFunction='Sum';$m.DataType='Double';$m.Source=Item $col 'Double' 0
 $m.Source.NullProcessing='Preserve'
 $m.Visible=$col -in 'KnownPopulation','CoveredPopulation'
}
$part=$group.Partitions.Add('Published')
$part.Source=[Microsoft.AnalysisServices.DsvTableBinding]::new($dsv.ID,$table.TableName)
$part.StorageMode='Molap'
$script=$cube.MdxScripts.Add('Calculations')
$command=[Microsoft.AnalysisServices.Command]::new()
$command.Text=@'
CALCULATE;
CREATE MEMBER CURRENTCUBE.[Measures].[OutsidePopulation] AS
 [Measures].[KnownPopulation]-[Measures].[CoveredPopulation];
CREATE MEMBER CURRENTCUBE.[Measures].[Gain] AS
 IIF([Province].[Province].CurrentMember.Level.Ordinal=0 AND
     NOT ([Method].[Method].CurrentMember IS [Method].[Method].&[B0]),
     NULL,[Measures].[AdditionalPopulation]);
CREATE MEMBER CURRENTCUBE.[Measures].[AfterRate] AS
 IIF(IsEmpty([Measures].[Gain]) OR CoalesceEmpty([Measures].[KnownPopulation],0)=0,
     NULL,[Measures].[AfterCoveredPopulation]/[Measures].[KnownPopulation]), FORMAT_STRING='0.00%';
'@
[void]$script.Commands.Add($command)
$settings=[Xml.XmlWriterSettings]::new();$settings.Indent=$true
$file=Join-Path $PSScriptRoot 'EVPlanning_OLAP.xmla'
$writer=[Xml.XmlWriter]::Create($file,$settings)
try {[Microsoft.AnalysisServices.Scripter]::WriteCreate($writer,$null,$db,$true,$false)} finally {$writer.Dispose()}
