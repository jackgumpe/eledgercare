param([Parameter(Mandatory)][string]$Dir)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")
$k=Get-Content -Raw "$Dir\known.json"|ConvertFrom-Json
$opt=New-Object Microsoft.Diagnostics.Tracing.Etlx.TraceLogOptions
$opt.LocalSymbolsOnly=$true
$l=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::OpenOrConvert("$Dir\known.etl",$opt)
$rows=[Collections.Generic.List[object]]::new()
$mods=@{}
try {
 foreach($ev in $l.Events){
   $t=$ev.GetType().Name
   if($t -eq 'SampledProfileTraceData' -and $ev.ThreadID -eq $k.tid -and $ev.ProcessID -eq $k.pid){
     $proc=$l.Processes.GetProcess($k.pid,$ev.TimeStampRelativeMSec)
     $f=$l.GetCallStackForEvent($ev)
     $frames=[Collections.Generic.List[object]]::new()
     while($null -ne $f -and $frames.Count -lt 100){
       $c=$f.CodeAddress
       $m=$proc.LoadedModules.GetModuleContainingAddress($c.Address,$ev.TimeStampRelativeMSec)
       if ($null -ne $m) {
         $mf=$m.ModuleFile
         $id=[string]$mf.ModuleFileIndex
         if (-not $mods.ContainsKey($id)){
          $mods[$id]=@{name=$mf.Name;path=$m.FilePath;pdb=[string]$mf.PdbSignature;age=$mf.PdbAge;size=$mf.ImageSize}
         }
         $frames.Add(@($id,([uint64]$c.Address-[uint64]$m.ImageBase)))
       } else {$frames.Add(@('unknown',0))}
       $f=$f.Caller
     }
     $rows.Add(@{kind='sample';qpc=$ev.TimeStampQPC;frames=$frames})
   } elseif ($t -eq 'CSwitchTraceData' -and ($ev.NewThreadID -eq $k.tid -or $ev.OldThreadID -eq $k.tid)){
     $rows.Add(@{kind='switch';qpc=$ev.TimeStampQPC;incoming=($ev.NewThreadID -eq $k.tid);state=[string]$ev.OldThreadState;reason=[string]$ev.OldThreadWaitReason})
   } elseif ($t -eq 'DispatcherReadyThreadTraceData' -and $ev.AwakenedThreadID -eq $k.tid){
     $rows.Add(@{kind='ready';qpc=$ev.TimeStampQPC})
   }
 }
 @{pid=$k.pid;tid=$k.tid;freq=[Diagnostics.Stopwatch]::Frequency;lost=$l.EventsLost;interval_ms=$l.SampleProfileInterval.TotalMilliseconds;modules=$mods;events=$rows}|ConvertTo-Json -Depth 8 -Compress|Set-Content -Encoding utf8 "$Dir\decoded.private.json"
} finally {$l.Dispose()}
