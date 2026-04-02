# Set up Windows Scheduled Tasks for PrestaShop development
# Usage: Run as Administrator: .\setup-scheduled-tasks.ps1

$SshHost = "YOUR_HOSTNAME"
$SshUser = "YOUR_USERNAME"
$LocalPort = 3307

Write-Host "=== PrestaShop Scheduled Tasks Setup ===" -ForegroundColor Cyan
Write-Host ""

# Task 1: Start SSH tunnel on login
$taskName = "PrestaShop-SSHTunnel"
Write-Host "Creating task: $taskName"

$tunnelAction = New-ScheduledTaskAction `
    -Execute "ssh" `
    -Argument "-N -L ${LocalPort}:127.0.0.1:3306 ${SshUser}@${SshHost}"

$tunnelTrigger = New-ScheduledTaskTrigger -AtLogOn
$tunnelSettings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries `
    -DontStopIfGoingOnBatteries `
    -RestartCount 3 `
    -RestartInterval (New-TimeSpan -Minutes 1)

try {
    Register-ScheduledTask `
        -TaskName $taskName `
        -Action $tunnelAction `
        -Trigger $tunnelTrigger `
        -Settings $tunnelSettings `
        -Description "Start SSH tunnel for PrestaShop MySQL access" `
        -Force
    Write-Host "  -> Created successfully" -ForegroundColor Green
} catch {
    Write-Host "  -> Failed: $_" -ForegroundColor Red
    Write-Host "  -> Try running as Administrator" -ForegroundColor Yellow
}

Write-Host ""

# Task 2: Periodic sync check (every 30 minutes)
$taskName2 = "PrestaShop-SyncCheck"
Write-Host "Creating task: $taskName2"

$syncAction = New-ScheduledTaskAction `
    -Execute "ssh" `
    -Argument "${SshUser}@${SshHost} `"bash ~/sync-check.sh`""

$syncTrigger = New-ScheduledTaskTrigger `
    -Once `
    -At (Get-Date) `
    -RepetitionInterval (New-TimeSpan -Minutes 30)

try {
    Register-ScheduledTask `
        -TaskName $taskName2 `
        -Action $syncAction `
        -Trigger $syncTrigger `
        -Settings $tunnelSettings `
        -Description "Check PrestaShop Git sync status every 30 minutes" `
        -Force
    Write-Host "  -> Created successfully" -ForegroundColor Green
} catch {
    Write-Host "  -> Failed: $_" -ForegroundColor Red
    Write-Host "  -> Try running as Administrator" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== Setup Complete ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "To view tasks:   Get-ScheduledTask | Where-Object TaskName -like 'PrestaShop*'"
Write-Host "To remove tasks: Unregister-ScheduledTask -TaskName 'PrestaShop-SSHTunnel'"
