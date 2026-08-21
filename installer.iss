[Setup]
AppName=Desktop Organizer
AppVersion=1.0
; Install into the user's local app data folder so admin rights aren't required
DefaultDirName={localappdata}\Programs\DesktopOrganizer
DefaultGroupName=Desktop Organizer
OutputDir=Output
OutputBaseFilename=DesktopOrganizer_Setup
Compression=lzma
SolidCompression=yes
SetupIconFile=icon.ico
DisableProgramGroupPage=yes
PrivilegesRequired=lowest

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\DesktopOrganizer.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Desktop Organizer"; Filename: "{app}\DesktopOrganizer.exe"; IconFilename: "{app}\icon.ico"
Name: "{autodesktop}\Desktop Organizer"; Filename: "{app}\DesktopOrganizer.exe"; IconFilename: "{app}\icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\DesktopOrganizer.exe"; Description: "{cm:LaunchProgram,Desktop Organizer}"; Flags: nowait postinstall skipifsilent
