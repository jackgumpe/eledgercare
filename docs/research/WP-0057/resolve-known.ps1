param([string]$Dir)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")
$k=Get-Content -Raw "$Dir\known.json"|ConvertFrom-Json
$target=[int]$k.tid
$opt=New-Object Microsoft.Diagnostics.Tracing.Etlx.TraceLogOptions
$opt.LocalSymbolsOnly=$true
$l=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::OpenOrConvert("$Dir\known.etl",$opt)
$freq=[Diagnostics.Stopwatch]::Frequency
$log=[IO.File]::CreateText("$Dir\symbol-private.log")
$reader=[Microsoft.Diagnostics.Symbols.SymbolReader]::new($log,("srv*"+$Dir+"\symbols*https://msdl.microsoft.com/download/symbols"),$null)
$looked=$false
$rows=[Collections.Generic.List[object]]::new()
foreach($ev in $l.Events){
 $t=$ev.GetType().Name
 if($t -eq 'SampledProfileTraceData' -and $ev.ThreadID -eq $target -and $ev.ProcessID -eq $k.pid){
  $f=$l.GetCallStackForEvent($ev);$frames=@()
  while($null -ne $f -and $frames.Count -lt 40){
   $c=$f.CodeAddress
   if(-not $looked -and $c.ModuleName -eq 'ntdll'){
     $l.CodeAddresses.LookupSymbolsForModule($reader,$c.ModuleFile)
     $log.Flush()
     $looked=$true
   }
   $frames+=,@([string]$c.ModuleName,[string]$c.FullMethodName,[string]$c.Address)
   $f=$f.Caller
  }
  $rows.Add(@{event='sample';qpc=$ev.TimeStampQPC;frames=$frames;ip=[string]$ev.InstructionPointer})
 } elseif ($t -eq 'CSwitchTraceData' -and ($ev.NewThreadID -eq $target -or $ev.OldThreadID -eq $target)){
  $rows.Add(@{event='switch';qpc=$ev.TimeStampQPC;incoming=($ev.NewThreadID -eq $target);state=[string]$ev.OldThreadState;reason=[string]$ev.OldThreadWaitReason})
 } elseif ($t -eq 'DispatcherReadyThreadTraceData' -and $ev.AwakenedThreadID -eq $target){
  $rows.Add(@{event='ready';qpc=$ev.TimeStampQPC})
 }
}
@{tid=$target;pid=$k.pid;freq=$freq;lost=$l.EventsLost;interval_ms=$l.SampleProfileInterval.TotalMilliseconds;events=$rows}|ConvertTo-Json -Depth 7 -Compress|Set-Content -Encoding utf8 "$Dir\refined.json"
$l.Dispose()
