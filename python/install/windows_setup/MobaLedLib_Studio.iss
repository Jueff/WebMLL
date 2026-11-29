; MobaLedLib Studio - Windows-Installer (Inno Setup 6)
; Datei-Version: 1.11 (2026-11-29)
; Erzeugt MobaLedLib_Studio_Setup_V<Version>.exe. Bauen: build_setup.cmd.
; Der Installer kopiert den Programmordner, richtet danach die Python-Umgebung ein (install_windows.cmd, ohne Konsolenfenster)
; und legt Symbole an. Das Protokoll zeigt das Fenster mll_progress.ps1 live. Er braucht keine Administratorrechte.
; Sprache: Deutsch, wenn Windows auf Deutsch steht, sonst Englisch. Die Datei ist UTF-8 mit BOM (Umlaute).

#define MyAppName "MobaLedLib Studio"
; Version kommt beim Bauen von build_setup.cmd (aus webmobaledlib.py, Zeile "# Version:"): ISCC /DMyAppVersion=5.88
#ifndef MyAppVersion
  #define MyAppVersion "0.0"
#endif
#define MyAppPublisher "MobaLedLib"
#define MyAppURL "https://wiki.mobaledlib.de"

[Setup]
AppId={{8F3C2A71-5B4E-4D9A-9C1F-6A2E7D3B0B51}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
DefaultDirName={localappdata}\MobaLedLibStudio
UsePreviousAppDir=yes
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
DisableDirPage=no
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=output
OutputBaseFilename=MobaLedLib_Studio_Setup_V{#MyAppVersion}
SetupIconFile=..\mobaledlib.ico
UninstallDisplayIcon={app}\install\mobaledlib.ico
UninstallDisplayName={#MyAppName}
Compression=lzma2/normal
SolidCompression=no
WizardStyle=modern

[Languages]
; Die erste Sprache ist die Vorgabe, wenn Windows keine der anderen Sprachen hat. Deutsch wird gewaehlt, wenn Windows Deutsch ist.
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"

[CustomMessages]
english.GroupAdditional=Additional icons:
german.GroupAdditional=Zusätzliche Symbole:
english.GroupInstall=Installation:
german.GroupInstall=Installation:
english.TaskDesktop=Create a desktop icon for "MobaLedLib Studio"
german.TaskDesktop=Symbol "MobaLedLib Studio" auf dem Desktop anlegen
english.TaskInstall=Set up the Python environment and packages now (5 to 15 minutes, internet required)
german.TaskInstall=Python-Umgebung und Pakete jetzt einrichten (5 bis 15 Minuten, Internet nötig)
english.IconComment=Start MobaLedLib Studio
german.IconComment=MobaLedLib Studio starten
english.IconWiki=Setup guide in the wiki
german.IconWiki=Anleitung im Wiki
english.IconUninstall=Uninstall MobaLedLib Studio
german.IconUninstall=MobaLedLib Studio deinstallieren

[Tasks]
Name: "desktopicon"; Description: "{cm:TaskDesktop}"; GroupDescription: "{cm:GroupAdditional}"
Name: "installdeps"; Description: "{cm:TaskInstall}"; GroupDescription: "{cm:GroupInstall}"

[Files]
; Der ganze Programmordner (die Ebene, in der webmobaledlib.py liegt). Dateien, die der Installer nicht braucht
; oder die persoenlich bzw. erzeugt sind, werden ausgelassen (wie in release_tools.py: SKIP_DIRS und SKIP_FILES).
; Upgrade: Programmdateien werden bei jeder Installation ersetzt. Vom Programm erzeugte Dateien
; (Ergebnisse von Generator und Uebersetzung, Konfiguration des Anwenders) werden NUR bei einer Erstinstallation
; kopiert (onlyifdoesntexist) und bleiben bei einem Upgrade unangetastet, wie in web_update.py (VOLATILE_PATHS, MUTABLE_DIRS).
Source: "mll_stop.ps1"; Flags: dontcopy
Source: "mll_progress.ps1"; Flags: dontcopy
Source: "run_install.cmd"; DestDir: "{app}\install"; Flags: ignoreversion
Source: "..\..\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "venv_web,venv,.pio,.git,.vs,.vscode,.idea,__pycache__,.pytest_cache,session-state,windows_setup,output,*.pyc,*.log,*.log.*,*.tmp,*.update.tmp,*.autosave.json,web_password.json,MobaLedTest_param.json,MobaLedTest_config.json,temp_workbook*,.update_*,processed_output,LEDs_AutoProg.h,fastBuild.cmd,fastBuild2.cmd,Start_AM328_Sub.cmd,Start_Arduino.cmd,Start_ESP32_Sub.cmd,Start_PICO_Sub.cmd,platformio.ini,*.elf,*.o,*.d,*.bin,*.pgf"
Source: "..\..\LEDs_AutoProg\LEDs_AutoProg.h"; DestDir: "{app}\LEDs_AutoProg"; Flags: onlyifdoesntexist
Source: "..\..\LEDs_AutoProg\*.cmd"; DestDir: "{app}\LEDs_AutoProg"; Flags: onlyifdoesntexist
Source: "..\..\platformio.ini"; DestDir: "{app}"; Flags: onlyifdoesntexist
Source: "..\..\processed_output\*"; DestDir: "{app}\processed_output"; Flags: onlyifdoesntexist recursesubdirs createallsubdirs
Source: "..\..\Configuration\*.bin"; DestDir: "{app}\Configuration"; Flags: onlyifdoesntexist
Source: "..\..\Configuration\*.elf"; DestDir: "{app}\Configuration"; Flags: onlyifdoesntexist
Source: "..\..\Configuration\*.o"; DestDir: "{app}\Configuration"; Flags: onlyifdoesntexist
Source: "..\..\Configuration\*.d"; DestDir: "{app}\Configuration"; Flags: onlyifdoesntexist
Source: "..\..\LEDs_AutoConfig\*.pgf"; DestDir: "{app}\LEDs_AutoConfig"; Flags: onlyifdoesntexist

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\install\start_windows.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\install\mobaledlib.ico"; Comment: "{cm:IconComment}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\install\start_windows.cmd"; WorkingDir: "{app}"; IconFilename: "{app}\install\mobaledlib.ico"; Comment: "{cm:IconComment}"; Tasks: desktopicon
Name: "{group}\{cm:IconWiki}"; Filename: "{#MyAppURL}/anleitungen/mobaledlibstudio/einfuehrung"
Name: "{group}\{cm:IconUninstall}"; Filename: "{uninstallexe}"

[UninstallDelete]
; Von der Installation erzeugte Ordner (Python-Umgebung, Cache). Die Benutzerdaten unter %APPDATA%\webMobaLedLib bleiben erhalten.
Type: filesandordirs; Name: "{app}\venv_web"
Type: filesandordirs; Name: "{app}\__pycache__"
Type: filesandordirs; Name: "{app}\_web\__pycache__"

[Code]
var
  RunLog: String;
  RunDone: String;

// Text je nach Sprache: De bei deutschem Windows, sonst En
function T(De, En: String): String;
begin
  if ActiveLanguage = 'german' then
    Result := De
  else
    Result := En;
end;

// Laufende Programme erkennen: Prozesse, deren Kommandozeile webmobaledlib oder start_windows enthaelt, aus JEDEM Ordner
// (Python des Programms, Startfenster). Die Anzahl kommt als Exitcode der PowerShell-Abfrage zurueck.
function CountRunning(): Integer;
var
  ResultCode: Integer;
begin
  Result := 0;
  // [w] und [s] verhindern, dass diese Abfrage sich selbst findet (ihre Kommandozeile enthaelt den Ausdruck)
  if Exec('powershell.exe', '-NoProfile -ExecutionPolicy Bypass -Command "$m=@(Get-CimInstance Win32_Process | Where-Object { ' +
          '$_.CommandLine -match ''[w]ebmobaledlib|[s]tart_windows'' }); exit $m.Count"',
          '', SW_HIDE, ewWaitUntilTerminated, ResultCode) then
    Result := ResultCode;
end;

// Beenden: erst sauber (Strg+C an das Programm), dann hart. Das Skript mll_stop.ps1 liegt im Installer (dontcopy).
procedure StopRunning();
var
  ResultCode: Integer;
  Script: String;
begin
  ExtractTemporaryFile('mll_stop.ps1');
  Script := ExpandConstant('{tmp}\mll_stop.ps1');
  Exec('powershell.exe', '-NoProfile -ExecutionPolicy Bypass -File "' + Script + '" "' + ExpandConstant('{app}') + '"',
       '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
end;

// Nach dem Kopieren: Fenster mll_progress.ps1 (zeigt das Protokoll live) und run_install.cmd (schreibt das Protokoll).
// Der Installer wartet, bis die Exitcode-Datei da ist. Das Fenster bleibt offen, bis man es schliesst.
procedure RunPythonSetup();
var
  RC: Integer;
  S: AnsiString;
  App, Lang: String;
begin
  App := ExpandConstant('{app}');
  RunLog := ExpandConstant('{tmp}\mll_install.log');
  RunDone := ExpandConstant('{tmp}\mll_install.done');
  DeleteFile(RunLog);
  DeleteFile(RunDone);
  ExtractTemporaryFile('mll_progress.ps1');
  if ActiveLanguage = 'german' then
    Lang := 'german'
  else
    Lang := 'english';
  Exec('powershell.exe', '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + ExpandConstant('{tmp}\mll_progress.ps1') +
       '" "' + RunLog + '" "' + RunDone + '" "' + Lang + '" "' + App + '\install"', '', SW_HIDE, ewNoWait, RC);
  if not Exec(ExpandConstant('{cmd}'), '/c ""' + App + '\install\run_install.cmd" "' + RunLog + '" "' + RunDone + '""',
              App + '\install', SW_HIDE, ewNoWait, RC) then
    SaveStringToFile(RunDone, '1', False);
  while not FileExists(RunDone) do
    Sleep(500);
  Sleep(300);
  LoadStringFromFile(RunDone, S);
  if StrToIntDef(Trim(S), 1) = 1 then
    MsgBox(T('Die Python-Umgebung konnte nicht eingerichtet werden. Das Programm ist kopiert. Die Ursache steht im Protokoll.',
             'The Python environment could not be set up. The program has been copied. The cause is in the log.'), mbError, MB_OK);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('installdeps') then
    RunPythonSetup();
end;

// Der Installationsordner darf kein Hochkomma (') und kein &-Zeichen enthalten (sonst scheitern die Skripte).
function NextButtonClick(CurPageID: Integer): Boolean;
var
  P: String;
  N: Integer;
begin
  Result := True;
  // Vor dem Kopieren: laeuft MobaLedLib Studio (auch aus anderen Ordnern), fragen, ob es automatisch beendet werden soll
  if CurPageID = wpReady then
  begin
    N := CountRunning();
    if N > 0 then
    begin
      if MsgBox(T('MobaLedLib Studio läuft noch (' + IntToStr(N) + ' Prozess(e), auch aus anderen Ordnern, zum Beispiel einer Entwicklungskopie). ' +
                  'Sollen alle jetzt automatisch beendet werden?' + #13#10 + #13#10 +
                  'Zuerst wird versucht, sauber zu beenden. Ungespeicherte Änderungen im Programm können trotzdem verloren gehen. ' +
                  'Im Browser geöffnete Seiten zeigen danach einen Verbindungsfehler.',
                  'MobaLedLib Studio is still running (' + IntToStr(N) + ' process(es), also from other folders, for example a development copy). ' +
                  'Should all of them be stopped automatically now?' + #13#10 + #13#10 +
                  'First an orderly shutdown is tried. Unsaved changes in the program may still be lost. ' +
                  'Pages open in the browser will show a connection error afterwards.'),
                mbConfirmation, MB_YESNO) = IDYES then
      begin
        StopRunning();
        if CountRunning() > 0 then
        begin
          MsgBox(T('Nicht alle Programme konnten beendet werden. Bitte MobaLedLib Studio von Hand beenden und danach erneut installieren.',
                   'Not all programs could be stopped. Please close MobaLedLib Studio manually and install again.'), mbError, MB_OK);
          Result := False;
        end;
      end
      else
      begin
        MsgBox(T('Die Installation wurde nicht gestartet. Bitte MobaLedLib Studio beenden und danach erneut installieren.',
                 'The installation was not started. Please close MobaLedLib Studio and install again.'), mbInformation, MB_OK);
        Result := False;
      end;
    end;
  end;
  if CurPageID = wpSelectDir then
  begin
    P := WizardDirValue;
    if (Pos('''', P) > 0) or (Pos('&', P) > 0) then
    begin
      MsgBox(T('Der Installationsordner darf kein Hochkomma und kein &-Zeichen enthalten. Bitte einen anderen Ordner wählen.',
               'The installation folder must not contain an apostrophe or an ampersand. Please choose another folder.'), mbError, MB_OK);
      Result := False;
    end;
  end;
end;
