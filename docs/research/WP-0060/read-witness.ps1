param([Parameter(Mandatory)][string]$Dir,[string]$SymbolCache)
$ErrorActionPreference='Stop'
$lib="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
$vs="$env:ProgramFiles\Microsoft Visual Studio\18\Community"
$env:PATH="$vs\Team Tools\DiagnosticsHub\Device\x64\Collector;$lib;$env:PATH"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$lib\Microsoft.Diagnostics.Tracing.TraceEvent.dll")



$k=Get-Content -Raw (Join-Path $Dir 'worker.json')|ConvertFrom-Json
$l=[Microsoft.Diagnostics.Tracing.Etlx.TraceLog]::OpenOrConvert((Join-Path $Dir 'capture.etl'))
$log=[IO.StringWriter]::new()
$cache=if($SymbolCache){$SymbolCache}else{Join-Path $env:USERPROFILE 'eLedgerCare-Speed/WP-0057/trace/symbols'}
$reader=[Microsoft.Diagnostics.Symbols.SymbolReader]::new($log,("srv*"+$cache),$null)
$seen=@{};$looked=$false;$sym=[Collections.Generic.List[object]]::new();$candidates=[Collections.Generic.List[object]]::new();$samples=[Collections.Generic.List[object]]::new()
foreach($e in $l.Events){
 if($e.GetType().Name -eq 'SampledProfileIntervalTraceData'){
  $candidates.Add(@{n=$e.EventName;q=[long]$e.TimeStampQPC;payload=@{NewInterval=[int]$e.NewInterval;OldInterval=[int]$e.OldInterval;SampleSource=[int]$e.SampleSource}})
 }
 if($e.GetType().Name -eq 'SampledProfileTraceData' -and $e.ThreadID -eq $k.tid -and $e.ProcessID -eq $k.pid){
  $samples.Add(@([long]$e.TimeStampQPC,[int]$e.ProcessorNumber))
  $f=$l.GetCallStackForEvent($e)
  if($null -ne $f -and $f.CodeAddress.ModuleName -eq 'ntdll'){
   $c=$f.CodeAddress
   if(!$looked){$l.CodeAddresses.LookupSymbolsForModule($reader,$c.ModuleFile);$looked=$true}
   $sym.Add(@{q=[long]$e.TimeStampQPC;rva=[long]$c.Address-[long]$c.ModuleFile.ImageBase;guid=[string]$c.ModuleFile.PdbSignature;age=$c.ModuleFile.PdbAge;name=[string]$c.FullMethodName;caller=[string]$f.Caller.CodeAddress.FullMethodName})
  }
 }
}
@{intervals=$candidates;samples=$samples;ntdll=$sym}|ConvertTo-Json -Depth 6 -Compress|Set-Content -Encoding utf8 (Join-Path $Dir 'witness.json')
$l.Dispose();$reader.Dispose()
