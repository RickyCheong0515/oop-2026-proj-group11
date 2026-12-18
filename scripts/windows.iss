[Setup]
AppId=StarDefender.Group11
AppName=Star Defender
AppVersion={#Version}
VersionInfoVersion={#Version}.0
DefaultDirName={localappdata}\Programs\StarDefender
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\StarDefender.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes

[Files]
Source: "{#GameDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{userprograms}\Star Defender"; Filename: "{app}\StarDefender.exe"
