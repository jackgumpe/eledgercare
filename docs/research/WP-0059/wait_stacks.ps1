param([Parameter(Mandatory)][string]$Dir, [Parameter(Mandatory)][string]$Request, [Parameter(Mandatory)][string]$Out, [switch]$IncludeKernelModules)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")
$req=Get-Content -Raw -LiteralPath $Request | ConvertFrom-Json
$log=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::new((Join-Path $Dir 'known.etlx'))
$modules=@{}
function Frames($f,$proc,$ms) {
 $chain=[Collections.Generic.List[object]]::new()
 while($null -ne $f -and $chain.Count -lt 180){
  $c=$f.CodeAddress
  $m=$proc.LoadedModules.GetModuleContainingAddress($c.Address,$ms)
  if($IncludeKernelModules -and $null -eq $m -and [uint64]$c.Address -gt [uint64]::MaxValue/2){
   $system=$log.Processes.GetProcess(4,$ms)
   if($null -ne $system){$m=$system.LoadedModules.GetModuleContainingAddress($c.Address,$ms)}
  }
  if($null -eq $m){$chain.Add(@('unknown',0))}else{
   $mf=$m.ModuleFile
   $key=[string]$mf.ModuleFileIndex
   $modules[$key]=@{name=$mf.Name;path=$m.FilePath;pdb=[string]$mf.PdbSignature;age=$mf.PdbAge;size=$mf.ImageSize}
   $chain.Add(@($key,([uint64]$c.Address-[uint64]$m.ImageBase)))
  }
  $f=$f.Caller
 }
 return ,$chain
}
$events=[Collections.Generic.List[object]]::new()
try{
 foreach($ev in $log.Events){
  $ns=[long]$ev.TimeStampQPC * 100L
  if($ns -lt $req.min_ns -or $ns -gt $req.max_ns){continue}
  $kind=$ev.GetType().Name
  if($kind -eq 'CSwitchTraceData' -and (($ev.OldThreadID -eq $req.tid -and $ev.OldProcessID -eq $req.pid) -or ($ev.NewThreadID -eq $req.tid -and $ev.NewProcessID -eq $req.pid))){
   $entry=$ev.NewThreadID -eq $req.tid
   $proc=$log.Processes.GetProcess($req.pid,$ev.TimeStampRelativeMSec)
   $stack=$null
   if($entry){$stack=$log.GetCallStackForEvent($ev)}else{
     $idx=[Microsoft.Diagnostics.Tracing.Etlx.TraceLogExtensions]::BlockingStack($ev)
     if([int]$idx -ge 0){$stack=$log.CallStacks[$idx]}
   }
   $events.Add(@{kind=$(if($entry){'in'}else{'out'});ns=$ns;index=[int]$ev.EventIndex;state=$(if(!$entry){[string]$ev.OldThreadState});cpu=[int]$ev.ProcessorNumber;reason=$(if(!$entry){[string]$ev.OldThreadWaitReason});mode=$(if(!$entry){[string]$ev.OldThreadWaitMode});frames=(Frames $stack $proc $ev.TimeStampRelativeMSec)})
  }elseif($kind -eq 'DispatcherReadyThreadTraceData' -and $ev.AwakenedThreadID -eq $req.tid){
   $own=$ev.ProcessID -eq $req.pid
   $chain=@()
   if($own){$proc=$log.Processes.GetProcess($req.pid,$ev.TimeStampRelativeMSec);$chain=Frames ($log.GetCallStackForEvent($ev)) $proc $ev.TimeStampRelativeMSec}
   $events.Add(@{kind='ready';ns=$ns;index=[int]$ev.EventIndex;target_pid=[int]$ev.AwakenedProcessID;waker_class=$(if($own){'same worker'}elseif($ev.ProcessID -eq 4){'system'}elseif($ev.ProcessID -gt 0){'other process'}else{'unresolved'});same_tid=($ev.ThreadID -eq $req.tid);adjust=[string]$ev.AdjustReason;flags=[string]$ev.Flags;frames=$chain})
  }
 }
 @{event_loss=$log.EventsLost;frequency=[Diagnostics.Stopwatch]::Frequency;events=$events;modules=$modules}|ConvertTo-Json -Depth 10 -Compress|Set-Content -LiteralPath $Out -Encoding utf8
}finally{$log.Dispose()}
