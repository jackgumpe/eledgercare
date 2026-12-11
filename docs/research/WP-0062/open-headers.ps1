param([Parameter(Mandatory)][string]$Unit)
$ErrorActionPreference='Stop'
$library="$env:ProgramFiles\Microsoft Visual Studio\18\Community\Common7\IDE\PrivateAssemblies"
[void][Reflection.Assembly]::LoadFrom("$env:ProgramFiles\dotnet\sdk\10.0.403\Extensions\Microsoft.Diagnostics.NETCore.Client.dll")
[void][Reflection.Assembly]::LoadFrom("$library\Microsoft.Diagnostics.FastSerialization.dll")
[void][Reflection.Assembly]::LoadFrom("$library\Microsoft.Diagnostics.Tracing.TraceEvent.dll")
$manifest=Get-Content -Raw -LiteralPath (Join-Path $Unit 'journal/lifecycle.json') | ConvertFrom-Json
$rows=foreach ($a in $manifest.artifacts) {
    $path=Join-Path $Unit $a.relative
    $source=$null
    try {
        $source=[Microsoft.Diagnostics.Tracing.ETWTraceEventSource]::new($path)
        [ordered]@{artifact=$a.relative;open=$true;reader_events_lost=$source.EventsLost}
    } catch {
        [ordered]@{artifact=$a.relative;open=$false;exception=$_.Exception.GetBaseException().GetType().Name}
    } finally {
        if ($source) {$source.Dispose()}
    }
}
ConvertTo-Json -InputObject @($rows) -Depth 5
