param([Parameter(Mandatory)][string]$Dir)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")


$ErrorActionPreference='Stop'
$opt=[Microsoft.Diagnostics.Tracing.Etlx.TraceLogOptions]::new()
$opt.LocalSymbolsOnly=$true
$l=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::OpenOrConvert((Join-Path $Dir 'capture.etl'),$opt)
$worker=$null;$procs=@{};$threads=@()
try{
 foreach($e in $l.Events){
  if($e.GetType().Name -eq 'ProcessTraceData' -and [int]$e.Opcode -eq 1){
   if($e.CommandLine -and $e.CommandLine.Contains((Join-Path $Dir 'worker.json')) -and $e.ImageFileName -like '*pythonw.exe'){
    $worker=@{pid=$e.ProcessID;start=$e.TimeStampQPC;image=[IO.Path]::GetFileName($e.ImageFileName);flags=[string]$e.Flags}
   }
   if($null -ne $worker -and $e.ParentID -eq $worker.pid -and $e.ImageFileName -like '*whoami.exe'){$worker.integrity_probe_observed=$true}
  }elseif($null -ne $worker -and $e.ProcessID -eq $worker.pid -and $e.GetType().Name -eq 'ThreadTraceData' -and [int]$e.Opcode -eq 1){
   $threads+=@(@{tid=$e.ThreadID;start=$e.TimeStampQPC;base_priority=$e.BasePriority})
  }
 }
 if($null -eq $worker -or !$threads.Length){throw 'Missing uniquely identified worker or initial thread'}
 $first=$threads|Sort-Object start|Select-Object -First 1
 $worker.tid=$first.tid;$worker.primary_thread_base_priority=$first.base_priority;$worker.thread_count=$threads.Length
 $worker|ConvertTo-Json|Set-Content -LiteralPath (Join-Path $Dir 'forensic-id.json') -Encoding utf8
}finally{$l.Dispose()}
