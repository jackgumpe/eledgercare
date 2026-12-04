param([Parameter(Mandatory)][string]$Plan)
$ErrorActionPreference = 'Stop'
$root = Join-Path $env:USERPROFILE 'eLedgerCare-Speed/WP-0050'
$planPath = (Resolve-Path -LiteralPath $Plan).Path
if ((Split-Path -Parent $planPath) -ne (Join-Path $root 'coord/plans') -or [IO.Path]::GetExtension($planPath) -ne '.json') { throw 'Unexpected plan path' }
$spec = Get-Content -LiteralPath $planPath -Raw | ConvertFrom-Json
$name = 'eLedgerCare-WP0050-' + [guid]::NewGuid().ToString('N')
$unit = [IO.Path]::GetFileNameWithoutExtension($planPath)
$out = Join-Path $root "runs/$unit"
if (Test-Path -LiteralPath $out) { throw 'Preserve existing unit' }
$receipt = Join-Path $out 'receipt.json'
$user = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$runner = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot 'supervise.py')).Path
$exe = Join-Path $env:LOCALAPPDATA 'Programs/Python/Python312/pythonw.exe'
$action = New-ScheduledTaskAction -Execute $exe -Argument ('-I -S -B "'+$runner+'" "'+$planPath+'"') -WorkingDirectory $root
$ceiling = [int]$spec.seconds + 100
if ($ceiling -lt 100 -or $ceiling -gt 14500) { throw 'Invalid duration' }
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds $ceiling) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$registered = $false
try {
    Register-ScheduledTask -TaskName $name -Principal $principal -Action $action -Settings $settings | Out-Null
    $registered = $true
    Start-ScheduledTask -TaskName $name
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while (-not (Test-Path -LiteralPath $receipt) -and $timer.Elapsed.TotalSeconds -lt $ceiling) {
        Start-Sleep -Seconds 1
        if ($timer.Elapsed.TotalSeconds -gt 8) {
            $task = Get-ScheduledTask -TaskName $name
            $info = Get-ScheduledTaskInfo -TaskName $name
            if ($task.State -ne 'Running' -and $info.LastRunTime.Year -ge 2026 -and $info.LastTaskResult -ne 0) { throw "Owned task ended ($($info.LastTaskResult))" }
        }
    }
    if (-not (Test-Path -LiteralPath $receipt)) { throw 'Owned unit exceeded its deadline' }
    $data = Get-Content -LiteralPath $receipt -Raw | ConvertFrom-Json
    [pscustomobject]@{unit=$unit;launched=$data.launched;exit=$data.exit;error=$data.error;seconds=$data.elapsed_s} | ConvertTo-Json -Compress
    if ($null -ne $data.error -or $data.exit -ne 0) { throw 'Unit withheld or failed; retained receipt' }
} finally {
    if ($registered) { Unregister-ScheduledTask -TaskName $name -Confirm:$false }
}
