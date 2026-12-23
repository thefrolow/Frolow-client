#include "version.iss"

[Setup]
AppId=FROLOW
AppName=FROLOW CLIENT
AppVersion={#Ver}
AppPublisher=FROLOW
DefaultDirName={localappdata}\Programs\FROLOW
DefaultGroupName=FROLOW CLIENT
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=installer
OutputBaseFilename=FrolowSetup
SetupIconFile=logo.ico
UninstallDisplayIcon={app}\FROLOW.exe
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
UsePreviousAppDir=yes
WizardStyle=modern

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "Создать ярлык на рабочем столе"; GroupDescription: "Дополнительные задачи:"; Flags: unchecked

[Files]
Source: "dist-release\FROLOW\FROLOW.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "dist-release\FROLOW\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\FROLOW CLIENT"; Filename: "{app}\FROLOW.exe"
Name: "{autodesktop}\FROLOW CLIENT"; Filename: "{app}\FROLOW.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\FROLOW.exe"; Description: "Запустить FROLOW CLIENT"; Flags: nowait postinstall skipifsilent
Filename: "{app}\FROLOW.exe"; Parameters: "--updated"; Flags: nowait skipifnotsilent
