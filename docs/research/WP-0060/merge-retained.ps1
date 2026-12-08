param([Parameter(Mandatory)][string]$Dir)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")


$inputs=[string[]]@(Get-ChildItem -LiteralPath $Dir -Filter 'WPR_initiated_eld060-0ef413b4d89c467bb69d25e2bab2d5c2_*.etl'|Sort-Object Name|% FullName)
if($inputs.Length -ne 4){throw "Expected four bound components"}
Write-Output ([Enum]::GetNames([Microsoft.Diagnostics.Tracing.Session.TraceEventMergeOptions]) -join ',')
$out=Join-Path $Dir 'capture.etl'
if(Test-Path -LiteralPath $out){throw "Output already exists"}
$dll=Join-Path $vs 'Team Tools/DiagnosticsHub/Device/x64/Collector/KernelTraceControl.dll'
if(!(Test-Path -LiteralPath $dll)){throw "Missing installed merge library"}
[void][Runtime.InteropServices.NativeLibrary]::Load($dll)
Add-Type -TypeDefinition @"
using System.Runtime.InteropServices;
public static class EldOfflineMerge {
 [DllImport("KernelTraceControl.dll",CharSet=CharSet.Unicode,ExactSpelling=true)]
 public static extern int CreateMergedTraceFile(string output,
 [MarshalAs(UnmanagedType.LPArray,ArraySubType=UnmanagedType.LPWStr,SizeParamIndex=2)] string[] input,
 int count, uint flags);
}
"@
$hr=[EldOfflineMerge]::CreateMergedTraceFile($out,$inputs,$inputs.Length,0)
if($hr -ne 0){throw "Merge returned $hr"}
