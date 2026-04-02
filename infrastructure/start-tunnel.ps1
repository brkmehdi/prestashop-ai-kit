# Start SSH tunnel for MySQL access to PrestaShop server
# Usage: .\start-tunnel.ps1
# Prerequisites: SSH key configured for YOUR_USERNAME@YOUR_HOSTNAME

$SshHost = "YOUR_HOSTNAME"
$SshUser = "YOUR_USERNAME"
$LocalPort = 3307
$RemoteHost = "127.0.0.1"
$RemotePort = 3306

Write-Host "Starting SSH tunnel: localhost:$LocalPort -> $RemoteHost`:$RemotePort via $SshUser@$SshHost"

# Check if tunnel is already running
$existing = Get-NetTCPConnection -LocalPort $LocalPort -ErrorAction SilentlyContinue
if ($existing) {
    Write-Host "Port $LocalPort is already in use. Tunnel may already be running." -ForegroundColor Yellow
    exit 0
}

# Start tunnel in background
$tunnelArgs = "-N", "-L", "${LocalPort}:${RemoteHost}:${RemotePort}", "${SshUser}@${SshHost}"
Start-Process -WindowStyle Hidden -FilePath "ssh" -ArgumentList $tunnelArgs

Write-Host "Tunnel started in background." -ForegroundColor Green
Write-Host "MySQL connection: mysql -h 127.0.0.1 -P $LocalPort -u `$PRESTA_DB_USER -p"
Write-Host ""
Write-Host "To stop: Get-Process ssh | Where-Object { `$_.CommandLine -like '*$LocalPort*' } | Stop-Process"
