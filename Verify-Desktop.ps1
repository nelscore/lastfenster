# Windows PowerShell 5.1. Read only. Never writes changes to the report.
param([int]$Port=0, [switch]$QueryOnly)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$query = Get-Content -LiteralPath './DesktopChecks.dax' -Encoding UTF8 -Raw
if ($query -notmatch '^EVALUATE' -or ([regex]::Matches($query, 'ROW\("Check"')).Count -ne 24) {
    throw 'Missing or incomplete query.'
}
if ($QueryOnly) { Write-Host '24 checks loaded. No DAX was executed.'; return }
if ($env:OS -ne 'Windows_NT') {throw 'Use Windows PowerShell with LASTFENSTER open in Power BI Desktop.'}
$desktop = @(Get-Process -Name PBIDesktop -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowTitle -match 'Lastfenster' })
if ($desktop.Count -ne 1) {throw 'Open exactly one Lastfenster report in Power BI Desktop and refresh it.'}
if (-not $Port) {
    $engine = @(Get-CimInstance Win32_Process -Filter "Name='msmdsrv.exe'" | Where-Object { $_.ParentProcessId -eq $desktop[0].Id })
    if ($engine.Count -ne 1) {throw 'Could not identify the report engine. Use -Port with the local port shown in DAX Studio.'}
    $ports = @(Get-NetTCPConnection -State Listen -OwningProcess $engine[0].ProcessId | Select-Object -ExpandProperty LocalPort -Unique)
    if ($ports.Count -ne 1) {throw 'Pass the local port shown in DAX Studio with -Port.'}
    $Port = [int]$ports[0]
}
if ($Port -lt 1 -or $Port -gt 65535) {throw 'Invalid local port.'}
$conn = New-Object System.Data.OleDb.OleDbConnection
$conn.ConnectionString = "Provider=MSOLAP;Data Source=localhost:$Port;Integrated Security=SSPI;Connect Timeout=10;"
try {
    $conn.Open()
    $cmd = $conn.CreateCommand()
    $cmd.CommandText = $query
    $cmd.CommandTimeout = 90
    $reader = $cmd.ExecuteReader()
    $rows = @(
        while ($reader.Read()) {
            [pscustomobject]@{Check=$reader.GetValue(0);Actual=$reader.GetValue(1);Expected=$reader.GetValue(2);Tolerance=$reader.GetValue(3);Result=$reader.GetValue(4)}
        }
    )
    $reader.Close()
    $rows | Export-Csv -Path './DesktopResults.csv' -NoTypeInformation -Encoding UTF8
    $rows | Format-Table -AutoSize
    $bad = @($rows | Where-Object { $_.Result -ne 'PASS' })
    if ($rows.Count -ne 24 -or $bad.Count -ne 0) {throw 'DAX validation incomplete or failed. Review DesktopResults.csv.'}
    Write-Host '24/24 DAX checks passed. Review the ten report pages separately.'
} finally {
    $conn.Dispose()
}
