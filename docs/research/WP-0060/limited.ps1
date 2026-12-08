param([string]$Py,[string]$Script,[string]$Result,[string]$TaskName)
$ErrorActionPreference='Stop'
if ($TaskName -notmatch '^eld060-[0-9a-f]{32}$' -or (Test-Path -LiteralPath $Result)) {throw 'Invalid unit identity'}
$p=New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
$a=New-ScheduledTaskAction -Execute $Py -Argument ('-I -B -S "'+$Script+'" "'+$Result+'"')
$settings=New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Seconds 45) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -Priority 5
$registered=$false
try {
 Register-ScheduledTask -TaskName $TaskName -Principal $p -Action $a -Settings $settings | Out-Null
 $registered=$true
 Start-ScheduledTask -TaskName $TaskName
 $until=[datetime]::UtcNow.AddSeconds(48)
 do {
  Start-Sleep -Milliseconds 100
  $task=Get-ScheduledTask -TaskName $TaskName
  $info=Get-ScheduledTaskInfo -TaskName $TaskName
  if ($info.LastRunTime.Year -ge 2026 -and $task.State -ne 'Running' -and $task.State -ne 'Queued') {break}
 } while ([datetime]::UtcNow -lt $until)
 if (-not (Test-Path -LiteralPath $Result) -or $task.State -eq 'Running' -or $info.LastTaskResult -ne 0) {throw "Owned fixture failed or timed out ($($info.LastTaskResult))"}
} finally {
 if($registered){
  if((Get-ScheduledTask -TaskName $TaskName).State -eq 'Running'){Stop-ScheduledTask -TaskName $TaskName}
  Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false
 }
}
