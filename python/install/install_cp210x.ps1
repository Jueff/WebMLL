# Datei-Version: 1.00 (2026-12-29) - install_cp210x.ps1
# Installiert unter Windows den USB-Treiber fuer CP2102/CP210x (Silicon Labs), den viele ESP32-Platinen brauchen.
# Quelle: Microsoft Update Catalog, Version 11.3.0.176 (von Microsoft signiert). Aufruf durch install_windows.bat.
#   -DownloadOnly   nur laden und pruefen, nichts installieren
# Ergebnis: 0 = installiert oder schon vorhanden, 1 = Fehler
param([switch]$DownloadOnly)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$Url = 'https://catalog.s.download.windowsupdate.com/c/msdownload/update/driver/drvs/2023/07/c3243804-72b1-4759-be92-419e1d136cfe_4219fddfce9ffd061ba3ac85e809b08e3db667a8.cab'
$Sha256 = '2A9FD8F7CEB5A704ECE04838D17A5034025F6DEC9226B657D0715C2C9A650A5C'
$MinBuild = 17134   # Windows 10 1803, steht so in silabser.inf

function Test-Cp210xDriver {
    [bool](Get-ChildItem "$env:windir\System32\DriverStore\FileRepository" -Directory -Filter 'silabser.inf_*' -ErrorAction SilentlyContinue)
}

$dir = Join-Path ([IO.Path]::GetTempPath()) ('mll_cp210x_' + [Guid]::NewGuid().ToString('N'))
$code = 1
try {
    if (-not $DownloadOnly -and (Test-Cp210xDriver)) {
        Write-Host 'Der USB-Treiber CP210x ist schon installiert.'
        exit 0
    }
    if ([Environment]::OSVersion.Version.Build -lt $MinBuild) { throw 'Der Treiber braucht mindestens Windows 10 Version 1803.' }
    New-Item -ItemType Directory -Path "$dir\files" | Out-Null
    Write-Host 'USB-Treiber CP210x laden (etwa 200 KB) ...'
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -UseBasicParsing -Uri $Url -OutFile "$dir\cp210x.cab" -TimeoutSec 120
    if ((Get-FileHash "$dir\cp210x.cab" -Algorithm SHA256).Hash -ne $Sha256) { throw 'Die Pruefsumme des Treibers stimmt nicht.' }
    & "$env:windir\System32\expand.exe" '-F:*' "$dir\cp210x.cab" "$dir\files" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Der Treiber konnte nicht entpackt werden.' }
    if ((Get-AuthenticodeSignature "$dir\files\silabser.cat").Status -ne 'Valid') { throw 'Die Signatur des Treibers ist nicht gueltig.' }
    if ($DownloadOnly) {
        Write-Host 'Der Treiber wurde geladen und geprueft (nicht installiert).'
        $code = 0
    } else {
        Write-Host 'Windows fragt jetzt nach der Erlaubnis (Benutzerkontensteuerung), bitte mit Ja bestaetigen ...'
        $p = Start-Process "$env:windir\System32\pnputil.exe" -ArgumentList "/add-driver `"$dir\files\silabser.inf`" /install" -Verb RunAs -Wait -PassThru -WindowStyle Hidden
        # pnputil meldet auch ohne angesteckte Platine einen Code ungleich 0, darum zaehlt der Treiberspeicher
        if (-not (Test-Cp210xDriver)) { throw "pnputil meldet den Fehler $($p.ExitCode)." }
        Write-Host 'Der USB-Treiber CP210x ist installiert.'
        if ($p.ExitCode -eq 3010) { Write-Host 'Bitte den PC neu starten.' }
        $code = 0
    }
} catch {
    Write-Host "Der USB-Treiber CP210x wurde nicht installiert: $($_.Exception.Message)"
} finally {
    if (Test-Path $dir) { Remove-Item $dir -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $code
