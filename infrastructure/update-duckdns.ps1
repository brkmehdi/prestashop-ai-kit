# Update DuckDNS dynamic DNS record
# Usage: .\update-duckdns.ps1
# Schedule this to run every 5 minutes via Task Scheduler
#
# Prerequisites:
#   1. Create a free account at https://www.duckdns.org
#   2. Add a subdomain (e.g., yourstore.duckdns.org)
#   3. Copy your token from the DuckDNS dashboard
#   4. Replace the placeholders below

$DuckDnsSubdomain = "YOUR_DUCKDNS_SUBDOMAIN"   # e.g., "mystore" (without .duckdns.org)
$DuckDnsToken = "YOUR_DUCKDNS_TOKEN"            # from duckdns.org dashboard
$LogFile = "$env:USERPROFILE\duckdns-update.log"

$timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

try {
    $url = "https://www.duckdns.org/update?domains=$DuckDnsSubdomain&token=$DuckDnsToken&ip="
    $response = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 10

    if ($response.Content.Trim() -eq "OK") {
        $logEntry = "[$timestamp] DuckDNS updated successfully"
    } else {
        $logEntry = "[$timestamp] DuckDNS update failed: $($response.Content)"
    }
} catch {
    $logEntry = "[$timestamp] DuckDNS update error: $_"
}

Add-Content -Path $LogFile -Value $logEntry
Write-Host $logEntry
