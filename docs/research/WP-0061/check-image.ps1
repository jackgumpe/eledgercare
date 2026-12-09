param([string]$Manifest,[string]$Source,[string]$OutFile)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")




$ref=@([Microsoft.Diagnostics.Tracing.Etlx.TraceLog].Assembly.Location,(Join-Path $lib 'Microsoft.Diagnostics.FastSerialization.dll'))
$ref+=@((Get-ChildItem (Join-Path $PSHOME 'ref/*.dll')).FullName)
Add-Type -Path $Source -ReferencedAssemblies $ref

$inputs=Get-Content -Raw -LiteralPath $Manifest|ConvertFrom-Json
$keys='image_id_records','image_id_at_worker_base','image_id_named_ntdll','rsds_records','rsds_at_worker_base','expected_guid_age_any','expected_guid_age_worker_base','worker_base_load_events','worker_base_nonzero_stamp_events','all_events','symbol_provider_events','worker_base_matching_pe_size_stamp_checksum'
$rows=foreach($s in $inputs){
 $v=[ImageIdentity]::Count($s.path,[int]$s.worker,[Convert]::ToUInt64($s.base,16),[Guid]$s.guid,1,$s.size,$s.stamp,$s.checksum)
 $r=[ordered]@{source=$s.label;sha256=$s.sha256}
 for($i=0;$i -lt $keys.Length;$i++){ $r[$keys[$i]]=$v[$i] }
 [PSCustomObject]$r
}
$rows|ConvertTo-Json|Set-Content -LiteralPath $OutFile -Encoding utf8
