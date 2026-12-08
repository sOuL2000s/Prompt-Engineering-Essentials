@echo off
title Advanced Intelligent System Dashboard
mode con: cols=110 lines=55
color 0B

:: --- CONFIGURATION ---
set "REFRESH_RATE=30"

:loop
cls
echo ==============================================================================================================
echo   WELCOME, %USERNAME%! 
echo   Intelligent System Monitor - Last Updated: %TIME%  [Refreshing every %REFRESH_RATE%s]
echo ==============================================================================================================

echo [ 1. LOCAL WEATHER ]
powershell -NoProfile -Command "try { $w = Invoke-RestMethod 'https://wttr.in?format=3' -ErrorAction Stop; Write-Host $w -ForegroundColor Cyan } catch { Write-Host 'Weather data unavailable' -ForegroundColor Gray }"

echo.
echo [ 2. CORE SYSTEM IDENTITY ]
for /f "tokens=2 delims==" %%a in ('wmic os get Caption /value 2^>nul') do set "OS=%%a"
for /f "tokens=2 delims==" %%a in ('wmic os get OSArchitecture /value 2^>nul') do set "ARCH=%%a"
for /f "tokens=2 delims==" %%a in ('wmic os get Version /value 2^>nul') do set "VER=%%a"
for /f "tokens=2 delims==" %%a in ('wmic computersystem get Model /value 2^>nul') do set "MODEL=%%a"
for /f "tokens=2 delims==" %%a in ('wmic baseboard get product /value 2^>nul') do set "BOARD=%%a"
for /f "tokens=2 delims==" %%a in ('wmic bios get serialnumber /value 2^>nul') do set "SN=%%a"
echo OS: %OS% (%ARCH%)
echo Build: %VER%
echo Hardware: %MODEL% ^| Motherboard: %BOARD%
echo Serial Number: %SN%
echo Uptime: 
powershell -NoProfile -Command "$ut = (Get-Date) - (gcim Win32_OperatingSystem).LastBootUpTime; '{0} Days, {1} Hours, {2} Minutes, {3} Seconds' -f $ut.Days, $ut.Hours, $ut.Minutes, $ut.Seconds"

echo.
echo [ 3. CPU AND PERFORMANCE ]
for /f "tokens=2 delims==" %%a in ('wmic cpu get name /value 2^>nul') do set "CPUNAME=%%a"
for /f "tokens=2 delims==" %%a in ('wmic cpu get NumberOfCores /value 2^>nul') do set "CORES=%%a"
for /f "tokens=2 delims==" %%a in ('wmic cpu get NumberOfLogicalProcessors /value 2^>nul') do set "LOGIC=%%a"
echo Processor: %CPUNAME%
echo Topology: %CORES% Physical Cores ^| %LOGIC% Logical Processors
powershell -NoProfile -Command "$load = (Get-WmiObject Win32_Processor | Measure-Object -Property LoadPercentage -Average).Average; $speed = (Get-CimInstance Win32_Processor).CurrentClockSpeed; Write-Host ('Current Load: {0}%% | Speed: {1} MHz' -f $load, $speed)"

echo.
echo [ 4. MEMORY (RAM) ANALYSIS ]
powershell -NoProfile -Command "$mem = Get-WmiObject Win32_OperatingSystem; $total = [math]::round($mem.TotalVisibleMemorySize / 1MB, 2); $free = [math]::round($mem.FreePhysicalMemory / 1MB, 2); $used = $total - $free; $percent = [math]::round(($used / $total) * 100, 1); Write-Host ('Total: {0} GB | Used: {1} GB ({2}%%) | Free: {3} GB' -f $total, $used, $percent, $free); if($percent -gt 85){ Write-Host 'WARNING: High Memory Usage detected!' -ForegroundColor Yellow }"

echo.
echo [ 5. STORAGE HEALTH AND CAPACITY ]
echo Drive   Type       Total Size   Free Space   Usage %%   Status
echo -----   ----       ----------   ----------   -------   ------
powershell -NoProfile -Command "Get-WmiObject Win32_LogicalDisk | ForEach-Object { $total = [math]::round($_.Size / 1GB, 2); if($total -gt 0){ $free = [math]::round($_.FreeSpace / 1GB, 2); $used = $total - $free; $percent = [math]::round(($used / $total) * 100, 1); $color = if($percent -gt 90){'Red'}else{'White'}; $type = switch($_.DriveType){2{'Removable'} 3{'Fixed'} 4{'Network'} 5{'CD-ROM'} default{'Unknown'}}; $status = if($percent -gt 90){'CRITICAL'}else{'OK'}; Write-Host (' {0,-7} {1,-10} {2,-12} {3,-12} {4}%%      {5}' -f $_.DeviceID, $type, ($total.ToString()+' GB'), ($free.ToString()+' GB'), $percent, $status) -ForegroundColor $color } }"

echo.
echo [ 6. GPU AND DISPLAY ]
powershell -NoProfile -Command "Get-CimInstance Win32_VideoController | ForEach-Object { Write-Host ('Adapter: {0} | Resolution: {1}x{2} @ {3}Hz' -f $_.Name, $_.CurrentHorizontalResolution, $_.CurrentVerticalResolution, $_.CurrentRefreshRate) }"

echo.
echo [ 7. NETWORK AND TRAFFIC ]
for /f "usebackq tokens=*" %%a in (`powershell -NoProfile -Command "(Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike '127*' -and $_.InterfaceAlias -notlike '*Loopback*' } | Select-Object -First 1).IPAddress"`) do set "IP=%%a"
for /f "usebackq tokens=*" %%a in (`powershell -NoProfile -Command "(Get-NetAdapter | Where-Object { $_.Status -eq 'Up' } | Select-Object -First 1).Name"`) do set "ADAPTER=%%a"
echo Active Adapter: %ADAPTER% ^| Local IP: %IP%
powershell -NoProfile -Command "$stat1 = Get-NetAdapterStatistics -Name '%ADAPTER%'; Start-Sleep -Seconds 1; $stat2 = Get-NetAdapterStatistics -Name '%ADAPTER%'; $down = [math]::round(($stat2.ReceivedBytes - $stat1.ReceivedBytes) / 1KB, 2); $up = [math]::round(($stat2.SentBytes - $stat1.SentBytes) / 1KB, 2); Write-Host ('Current Traffic -> Download: {0} KB/s | Upload: {1} KB/s' -f $down, $up) -ForegroundColor Yellow"
powershell -NoProfile -Command "if (Test-Connection -ComputerName 8.8.8.8 -Count 1 -Quiet) { Write-Host 'Internet: Connected (Google DNS Reachable)' -ForegroundColor Green } else { Write-Host 'Internet: Disconnected' -ForegroundColor Red }"

echo.
echo [ 8. TOP RESOURCE CONSUMERS ]
echo PID    Process Name          Memory (MB)
echo ---    ------------          -----------
powershell -NoProfile -Command "Get-Process | Sort-Object WorkingSet64 -Descending | Select-Object -First 5 | ForEach-Object { Write-Host ('{0,-6} {1,-20} {2}' -f $_.Id, $_.ProcessName, ([math]::round($_.WorkingSet64 / 1MB, 2))) }"

echo.
echo ==============================================================================================================
echo Press CTRL+C to exit.
echo ==============================================================================================================

timeout /t %REFRESH_RATE% > nul
goto loop
