param([Parameter(Mandatory)][string]$Dir,[switch]$Forensic)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")


$ErrorActionPreference='Stop'
$idFile=if($Forensic){'forensic-id.json'}else{'worker.json'}
$k=Get-Content -Raw -LiteralPath (Join-Path $Dir $idFile)|ConvertFrom-Json
if($null -ne $k.error){throw "Worker returned failure"}
$opt=[Microsoft.Diagnostics.Tracing.Etlx.TraceLogOptions]::new()
$opt.LocalSymbolsOnly=$true
$l=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::OpenOrConvert((Join-Path $Dir 'capture.etl'),$opt)
$events=[Collections.Generic.List[object]]::new()
$marks=[Collections.Generic.List[object]]::new()
$life=[Collections.Generic.List[object]]::new()
$hist=@{};$cores=@{};$used=@{};$baseCounts=@{};$links=@{};$modulesSeen=0;$crcSamples=[Collections.Generic.List[object]]::new()
$guid=[guid]'7948046e-65ce-4a62-874e-af891e412c3b'
function Add-Observation($type,$ev){
 if(!$hist.ContainsKey($type)){$hist[$type]=@{base=0;attached=0}}
 $hist[$type].base++
 $key=([string]$ev.TimeStampQPC)+"/"+([string]$ev.ProcessorNumber);$links[$key]=$type
 $ix=$l.GetCallStackIndexForEvent($ev)
 if([int]$ix -ge 0){$hist[$type].attached++}
 return $ix
}
try{
 foreach($ev in $l.Events){
  $type=$ev.GetType().Name;$q=[long]$ev.TimeStampQPC
  if($type -in @('CSwitchTraceData','SampledProfileTraceData','DispatcherReadyThreadTraceData')){
   $cpu=[int]$ev.ProcessorNumber
   if(!$cores.ContainsKey($cpu)){$cores[$cpu]=@($q,$q)}else{$cores[$cpu][1]=$q}
   $baseCounts[$type]=1+$baseCounts[$type]
  }
  if($type -eq 'ImageLoadTraceData' -and $ev.ProcessID -eq $k.pid){$modulesSeen++}
  if($ev.ProviderGuid -eq $guid -and $ev.ProcessID -eq $k.pid -and $ev.ThreadID -eq $k.tid){
   $msg=[Text.Encoding]::Unicode.GetString($ev.EventData()).TrimEnd([char]0)
   if($msg -match '^ELD060-([0-3])$'){$marks.Add(@([int]$Matches[1],$q))}
  }elseif($type -eq 'ProcessTraceData' -and $ev.ProcessID -eq $k.pid){
   $life.Add(@('process',[int]$ev.Opcode,$q))
  }elseif($type -eq 'ThreadTraceData' -and $ev.ProcessID -eq $k.pid -and $ev.ThreadID -eq $k.tid){
   $life.Add(@('thread',[int]$ev.Opcode,$q))
  }elseif($type -eq 'CSwitchTraceData'){
   if($ev.NewThreadID -eq $k.tid -and $ev.NewProcessID -eq $k.pid){
    $used[[int]$ev.ProcessorNumber]=1;$events.Add(@($q,'in'));$null=Add-Observation 'CSwitch' $ev
   }elseif($ev.OldThreadID -eq $k.tid -and $ev.OldProcessID -eq $k.pid){
    $state=switch([string]$ev.OldThreadState){'Wait'{'wait'} 'Waiting'{'wait'} 'Ready'{'out_ready'} default{'other'}}
    $events.Add(@($q,$state))
   }
  }elseif($type -eq 'DispatcherReadyThreadTraceData' -and $ev.AwakenedThreadID -eq $k.tid -and $ev.AwakenedProcessID -eq $k.pid){
   $events.Add(@($q,'ready'));$null=Add-Observation 'ReadyThread' $ev
  }elseif($type -eq 'SampledProfileTraceData' -and $ev.ProcessID -eq $k.pid -and $ev.ThreadID -eq $k.tid){
   $idx=Add-Observation 'SampledProfile' $ev
   if([int]$idx -ge 0){
    $f=$l.CallStacks[$idx]
    for($depth=0; $null -ne $f -and $depth -lt 6; $depth++){
     $addr=$f.CodeAddress;$mf=$addr.ModuleFile
     if($mf.Name -eq 'ntdll' -and $mf.ImageBase -le $addr.Address -and $addr.Address -lt $mf.ImageEnd){
      $crcSamples.Add(@{q=$q;depth=$depth;rva=[uint64]$addr.Address-[uint64]$mf.ImageBase;guid=[string]$mf.PdbSignature;age=$mf.PdbAge;size=$mf.ImageSize});break
     }
     $f=$f.Caller
    }
   }
  }
 }
 $type=$l.GetType();$freq=$null
 while($null -ne $type -and $null -eq $freq){
  $field=$type.GetField('_QPCFreq',[Reflection.BindingFlags]'Instance,NonPublic,Public,DeclaredOnly')
  if($null -ne $field){$freq=$field.GetValue($l)};$type=$type.BaseType
 }
 $raw=[Microsoft.Diagnostics.Tracing.ETWTraceEventSource]::new((Join-Path $Dir 'capture.etl'))
 $intervalEvents=[Collections.Generic.List[object]]::new();$rCounts=@{};$rAt=@{};$headers=[Collections.Generic.List[object]]::new()
 try{
  $captureInterval={param($x) $intervalEvents.Add(@{event=$x.EventName;source=[int]$x.SampleSource;new=[int]$x.NewInterval;old=[int]$x.OldInterval;q=[long]$x.TimeStampQPC})}
  $raw.Kernel.add_PerfInfoSetInterval($captureInterval);$raw.Kernel.add_PerfInfoCollectionStart($captureInterval)
  $raw.Kernel.add_EventTraceHeader({param($x) $headers.Add(@{freq=$x.PerfFreq;lost=$x.EventsLost;buffers_lost=$x.BuffersLost;flags=$x.ReservedFlags})})
  $cb={param($x)
   $nm=$x.GetType().Name;$rCounts[$nm]=1+$rCounts[$nm]
   $key=([string]$x.EventTimeStampQPC)+"/"+([string]$x.ProcessorNumber)
   if($links.ContainsKey($key)){$k2=$links[$key];$rAt[$k2]=1+$rAt[$k2]}
  }
  $raw.Kernel.add_StackWalkStack($cb);$raw.Kernel.add_StackWalkStackKeyKernel($cb);$raw.Kernel.add_StackWalkStackKeyUser($cb)
  [void]$raw.GetType().GetMethod("Process",[type[]]@()).Invoke($raw,@())
 }finally{$raw.Dispose()}
 $coverage=@($used.Keys|Sort-Object|ForEach-Object {@([int]$_,[long]$cores[$_][0],[long]$cores[$_][1]) -join ','})
 @{freq=$freq;interval_events=$intervalEvents;raw_headers=$headers;raw_stack_counts=$rCounts;raw_stack_matches=$rAt;core_coverage=$coverage;system_events=$baseCounts;worker_image_events=$modulesSeen;step_ms=$l.SampleProfileInterval.TotalMilliseconds;lost=$l.EventsLost;life=$life;markers=$marks;events=$events;attachments=$hist;ntdll_samples=$crcSamples}|ConvertTo-Json -Depth 8 -Compress|Set-Content -Encoding utf8 -LiteralPath (Join-Path $Dir 'filtered.json')
}finally{$l.Dispose()}
