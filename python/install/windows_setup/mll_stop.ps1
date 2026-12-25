# Datei-Version: 1.01 (2026-11-29) - mll_stop.ps1
# 1.01: findet Instanzen aus allen Ordnern (nicht nur dem Installationsordner); AppDir nur noch zur Information
# Beendet MobaLedLib Studio vor der Installation: zuerst sauber (Strg+C im Konsolenfenster des Programms: Der Server
# beendet sich, die Browser bekommen die Meldung), danach hart. Aufruf: powershell -File mll_stop.ps1 "<Installationsordner>"
# Nur ASCII-Zeichen (Windows PowerShell liest die Datei ohne UTF-8-Kennung als ANSI).
param([string]$AppDir)

$ErrorActionPreference = 'SilentlyContinue'

function Get-MllProcesses {
    # Prozesse des Programms (Python, Startfenster) aus JEDEM Ordner. [w] und [s] verhindern, dass dieses Skript sich selbst findet.
    @(Get-CimInstance Win32_Process | Where-Object {
        $_.CommandLine -match '[w]ebmobaledlib|[s]tart_windows'
    })
}

Add-Type -Namespace MllStop -Name Con -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern bool AttachConsole(uint pid);
[DllImport("kernel32.dll")] public static extern bool FreeConsole();
[DllImport("kernel32.dll")] public static extern bool GenerateConsoleCtrlEvent(uint type, uint group);
[DllImport("kernel32.dll")] public static extern bool SetConsoleCtrlHandler(IntPtr handler, bool add);
'@

$pythons = @(Get-MllProcesses | Where-Object { $_.Name -match '^python' })

# 1. Sauber: Strg+C an das Konsolenfenster des Programms
foreach ($pp in $pythons) {
    [void][MllStop.Con]::FreeConsole()
    if ([MllStop.Con]::AttachConsole([uint32]$pp.ProcessId)) {
        [void][MllStop.Con]::SetConsoleCtrlHandler([IntPtr]::Zero, $true)   # dieses PowerShell selbst nicht beenden
        [void][MllStop.Con]::GenerateConsoleCtrlEvent(0, 0)                 # CTRL_C_EVENT
        Start-Sleep -Milliseconds 300
        [void][MllStop.Con]::FreeConsole()
    }
}

# 2. Warten, bis das Programm von allein beendet ist (hoechstens 20 Sekunden)
for ($t = 0; $t -lt 20; $t++) {
    $alive = @($pythons | Where-Object { Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue })
    if ($alive.Count -eq 0) { break }
    Start-Sleep -Seconds 1
}

# 3. Rest hart beenden (Python, die Startfenster)
Get-MllProcesses | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 1
exit 0
