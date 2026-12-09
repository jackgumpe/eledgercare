param([string]$Dir,[string]$Source)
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
$w=Get-Content -Raw (Join-Path $Dir 'worker.json')|ConvertFrom-Json
[BaseSamples]::Extract((Join-Path $Dir 'capture.etl'),(Join-Path $Dir 'raw.tsv'),[int]$w.pid,[int]$w.tid)

# Gather the privately retained address map independently of stack attachment.
$opt=[Microsoft.Diagnostics.Tracing.Etlx.TraceLogOptions]::new()
$opt.LocalSymbolsOnly=$true
$l=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::OpenOrConvert((Join-Path $Dir 'capture.etl'),$opt)
try {
 $loads=[Collections.Generic.List[object]]::new()
 $type=[Microsoft.Diagnostics.Tracing.Etlx.TraceLoadedModule]
 $flags=[Reflection.BindingFlags]'Instance,NonPublic'
 $begin=$type.GetField('loadTimeQPC',$flags)
 $end=$type.GetField('unloadTimeQPC',$flags)
 foreach($proc in $l.Processes){
  if($proc.ProcessID -notin @(0,4,[int]$w.pid)){continue}
  foreach($lm in $proc.LoadedModules){
   $m=$lm.ModuleFile
   $loads.Add(@{pid=$proc.ProcessID;base=('{0:x}' -f [uint64]$lm.ImageBase);image_size=[long]$m.ImageSize;path=[string]$m.FilePath;name=[string]$m.Name;
    start=[long]$begin.GetValue($lm);end=[long]$end.GetValue($lm);guid=[string]$m.PdbSignature;age=[int]$m.PdbAge;checksum=[long]$m.ImageChecksum;stamp=[long]$m.ImageId})
  }
 }
 $stack=[Collections.Generic.List[object]]::new()
 foreach($ev in $l.Events){
  if($ev.GetType().Name -ne 'SampledProfileTraceData' -or $ev.ProcessID -ne $w.pid -or $ev.ThreadID -ne $w.tid){continue}
  $idx=$l.GetCallStackIndexForEvent($ev);$leaf=$null
  if([int]$idx -ge 0){$leaf=('{0:x}' -f [uint64]$l.CallStacks[$idx].CodeAddress.Address)}
  $stack.Add(@{q=[long]$ev.TimeStampQPC;cpu=[int]$ev.ProcessorNumber;pc=('{0:x}' -f [uint64]$ev.InstructionPointer);leaf=$leaf})
 }
 @{modules=$loads;target=$stack;events_lost=$l.EventsLost}|ConvertTo-Json -Depth 6 -Compress|Set-Content -LiteralPath (Join-Path $Dir 'maps.json') -Encoding utf8
} finally {$l.Dispose()}
