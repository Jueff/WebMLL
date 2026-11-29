# Datei-Version: 1.01 (2026-11-29) - mll_progress.ps1
# Fenster fuer den Installer: zeigt das Protokoll von install_windows.cmd LIVE (Timer, scrollt mit), farbig:
# Fehler rot, Warnung gelb, OK/Erfolg gruen, uebrige Zeilen schwarz. Meldet das Ergebnis und bleibt offen, bis "Schliessen".
# Der Installer wartet auf die Exitcode-Datei.
# Aufruf: powershell -File mll_progress.ps1 <Protokolldatei> <Exitcode-Datei> <german|english> <Installationsordner>
# 1.01: farbige Ausgabe (RichTextBox) mit Zeilenfarbe nach Stichwort
param(
    [string]$LogPath,
    [string]$DonePath,
    [string]$Lang = 'english',
    [string]$InstallDir = ''
)

$ErrorActionPreference = 'SilentlyContinue'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

$de = ($Lang -eq 'german')
function T([string]$a, [string]$b) { if ($de) { $a } else { $b } }

# Farbe je Zeile nach Stichwort. Reihenfolge: Fehler vor Warnung vor OK.
$redWords    = 'FEHLER|Fehler|ERROR|Error|failed|Failed|fehlgeschlagen|konnte nicht|Traceback|Exception'
$yellowWords = 'WARNUNG|Warnung|WARNING|Warning|HINWEIS|Hinweis|Probleme|nicht gefunden'
$greenWords  = '\bOK\b|erfolgreich|Erfolgreich|Fertig|ist installiert|ist schon installiert|Successfully|eingerichtet|Gefunden:|installiert:'
function Get-LineColor([string]$line) {
    # "Kein Fehler gefunden" ist eine gute Meldung: vor dem Stichwort Fehler pruefen
    if ($line -match '\b[Kk]ein(e)? [Ff]ehler\b|\bNo errors?\b') { return [System.Drawing.Color]::ForestGreen }
    if ($line -match $redWords)    { return [System.Drawing.Color]::Red }
    if ($line -match $yellowWords) { return [System.Drawing.Color]::DarkGoldenrod }
    if ($line -match $greenWords)  { return [System.Drawing.Color]::ForestGreen }
    return [System.Drawing.Color]::Black
}

$script:finished = $false
$script:shown = 0
$enc = [System.Text.Encoding]::GetEncoding(1252)

$form = New-Object System.Windows.Forms.Form
$form.Text = T 'MobaLedLib Studio - Python-Umgebung und Pakete' 'MobaLedLib Studio - Python environment and packages'
$form.Size = New-Object System.Drawing.Size(780, 540)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.MinimizeBox = $false
$form.TopMost = $true
$form.Font = New-Object System.Drawing.Font('Segoe UI', 9)

$status = New-Object System.Windows.Forms.Label
$status.Location = New-Object System.Drawing.Point(12, 10)
$status.Size = New-Object System.Drawing.Size(740, 44)
$status.Text = T 'Die Python-Umgebung und die Pakete werden installiert. Das dauert 5 bis 15 Minuten (Internet nötig).' 'The Python environment and packages are being installed. This takes 5 to 15 minutes (internet required).'
$form.Controls.Add($status)

$box = New-Object System.Windows.Forms.RichTextBox
$box.Location = New-Object System.Drawing.Point(12, 58)
$box.Size = New-Object System.Drawing.Size(740, 390)
$box.ReadOnly = $true
$box.BackColor = [System.Drawing.Color]::White
$box.Font = New-Object System.Drawing.Font('Consolas', 9)
$form.Controls.Add($box)

$btn = New-Object System.Windows.Forms.Button
$btn.Location = New-Object System.Drawing.Point(620, 458)
$btn.Size = New-Object System.Drawing.Size(132, 30)
$btn.Text = T 'Schließen' 'Close'
$btn.Enabled = $false
$btn.Add_Click({ $form.Close() })
$form.Controls.Add($btn)

# Neue vollstaendige Zeilen anhaengen, jede in ihrer Farbe
function Add-NewLines([string[]]$lines) {
    foreach ($l in $lines) {
        $clean = $l.TrimEnd("`r")
        $box.SelectionStart = $box.TextLength
        $box.SelectionLength = 0
        $box.SelectionColor = Get-LineColor $clean
        $box.AppendText($clean + "`r`n")
    }
    $box.SelectionStart = $box.TextLength
    $box.ScrollToCaret()
}

function Read-Log() {
    if (-not (Test-Path -LiteralPath $LogPath)) { return $null }
    $fs = [System.IO.File]::Open($LogPath, 'Open', 'Read', 'ReadWrite')
    $sr = New-Object System.IO.StreamReader($fs, $enc)
    $txt = $sr.ReadToEnd()
    $sr.Close()
    $fs.Close()
    return $txt
}

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = 500
$timer.Add_Tick({
    try {
        $txt = Read-Log
        if ($txt -ne $null) {
            $lines = $txt -split "`n"
            # Die letzte Zeile ist unvollstaendig, solange kein Zeilenende kommt: nur vollstaendige Zeilen zeigen
            $complete = $lines.Count - 1
            if ($complete -gt $script:shown) {
                Add-NewLines ($lines[$script:shown..($complete - 1)])
                $script:shown = $complete
            }
        }
    } catch { }

    if (Test-Path -LiteralPath $DonePath) {
        $timer.Stop()
        $rc = 1
        try { $rc = [int]((Get-Content -LiteralPath $DonePath -Raw).Trim()) } catch { }
        # Rest des Protokolls (auch die letzte Zeile ohne Zeilenende) anzeigen
        try {
            $txt = Read-Log
            if ($txt -ne $null) {
                $lines = $txt -split "`n"
                if ($lines.Count -gt $script:shown) {
                    Add-NewLines ($lines[$script:shown..($lines.Count - 1)])
                    $script:shown = $lines.Count
                }
            }
        } catch { }
        if ($InstallDir -and (Test-Path -LiteralPath $LogPath)) {
            Copy-Item -LiteralPath $LogPath -Destination (Join-Path $InstallDir 'install_protokoll.txt') -Force
        }
        if ($rc -eq 0) {
            $status.ForeColor = [System.Drawing.Color]::ForestGreen
            $status.Text = T 'Die Python-Umgebung und die Pakete sind eingerichtet. Schließen klicken, dann fertigstellen.' 'The Python environment and the packages are set up. Click Close, then finish.'
        } elseif ($rc -eq 2) {
            $status.ForeColor = [System.Drawing.Color]::DarkGoldenrod
            $status.Text = T 'Eingerichtet, der Test meldet Probleme. Details stehen im Protokoll.' 'Set up, but the test reports problems. See the log.'
        } else {
            $status.ForeColor = [System.Drawing.Color]::Red
            $status.Text = T 'Die Python-Umgebung konnte nicht eingerichtet werden. Die Ursache steht im Protokoll. Danach install_windows.cmd im Ordner install erneut ausführen.' 'The Python environment could not be set up. The cause is in the log. Then run install_windows.cmd in the install folder again.'
        }
        $script:finished = $true
        $btn.Enabled = $true
        $form.TopMost = $false
    }
})

$form.Add_Shown({ $timer.Start() })
# Solange die Installation laeuft, laesst sich das Fenster nicht schliessen (sonst fehlt die Meldung am Ende)
$form.Add_FormClosing({ param($s, $e) if (-not $script:finished) { $e.Cancel = $true } })
[void]$form.ShowDialog()
exit 0
