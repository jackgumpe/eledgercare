param([Parameter(Mandatory)][string]$Dir,[string]$Request,[string]$Out)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")


$log=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::new((Join-Path $Dir 'known.etlx'))
$w=Get-Content -Raw -LiteralPath $Request|ConvertFrom-Json
$mod=@{};$rows=[Collections.Generic.List[object]]::new();$types=@{};$worker=@{}
try{
 foreach($ev in $log.Events){
  $type=$ev.GetType().Name;$types[$type]=1
  $ns=[long]$ev.TimeStampQPC * 100L
  if($ns -lt $w.min_ns -or $ns -gt $w.max_ns){continue}
  if($ev.ProcessID -eq $w.pid -and $ev.ThreadID -eq $w.tid){$worker[$type]=1+$worker[$type]}
  if($type -eq 'CSwitchTraceData' -and $ev.OldThreadID -eq $w.tid -and $ev.OldProcessID -eq $w.pid -and $ns -in $w.waits.out_ns){
   $ix=[Microsoft.Diagnostics.Tracing.Etlx.TraceLogExtensions]::BlockingStack($ev);$f=if([int]$ix -ge 0){$log.CallStacks[$ix]};$which='worker blocking stack'
  }elseif($type -eq 'DispatcherReadyThreadTraceData' -and $ev.AwakenedThreadID -eq $w.tid -and $ev.AwakenedProcessID -eq $w.pid -and $ns -in $w.waits.end_wait_ns -and [string]$ev.Flags -match 'ReadiedFromDPC'){
   $f=$log.GetCallStackForEvent($ev);$which='target ready DPC kernel prefix'
  }else{continue}
  $frames=[Collections.Generic.List[object]]::new()
  for($i=0;$null -ne $f -and $i -lt 180;$i++){
   $c=$f.CodeAddress;$mf=$c.ModuleFile
   if([uint64]$c.Address -le [uint64]::MaxValue/2){break}
   if($null -ne $mf -and $mf.ImageBase -le $c.Address -and $c.Address -lt $mf.ImageEnd){
    $key=[string]$mf.ModuleFileIndex
    $mod[$key]=@{name=$mf.Name;path=$mf.FilePath;guid=[string]$mf.PdbSignature;age=[int]$mf.PdbAge;size=[int]$mf.ImageSize}
    $frames.Add(@($i,$key,([uint64]$c.Address-[uint64]$mf.ImageBase)))
   }
   $f=$f.Caller
  }
  $rows.Add(@{ns=$ns;index=[int]$ev.EventIndex;kind=$which;frames=$frames})
 }
 @{modules=$mod;events=$rows;schema=@($types.Keys|Sort-Object);worker_events=$worker}|ConvertTo-Json -Depth 7 -Compress|Set-Content -LiteralPath $Out -Encoding utf8
}finally{$log.Dispose()}
