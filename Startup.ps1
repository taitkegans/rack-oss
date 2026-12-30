param([switch]$Remove)
$ErrorActionPreference = "Stop"
$name = 'Rack Resale Desk'
if ($Remove) {
    Unregister-ScheduledTask -TaskName $name -Confirm:$false
    exit
}
$who = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$action = New-ScheduledTaskAction -Execute "$PSScriptRoot\.venv\Scripts\pythonw.exe" -Argument 'app.py --quiet' -WorkingDirectory $PSScriptRoot
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $who
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartInterval (New-TimeSpan -Minutes 2) -RestartCount 3
Register-ScheduledTask -TaskName $name -Action $action -Trigger $trigger -Settings $settings -User $who -RunLevel Limited
