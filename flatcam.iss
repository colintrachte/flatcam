[Setup]
AppName=FlatCAM Evo Beta
AppVersion=8.996
AppPublisher=Marius Stanciu
DefaultDirName={autopf}\FlatCAM
DefaultGroupName=FlatCAM
OutputBaseFilename=FlatCAM_8.996_Setup
OutputDir=installer_output
Compression=lzma2/ultra64
SolidCompression=yes
SetupIconFile=assets\resources\flatcam_icon256.ico
ArchitecturesInstallIn64BitMode=x64
MinVersion=6.1sp1

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional icons:"; Flags: unchecked

[Files]
Source: "dist\FlatCAM\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\FlatCAM"; Filename: "{app}\FlatCAM.exe"
Name: "{group}\Uninstall FlatCAM"; Filename: "{uninstallexe}"
Name: "{commondesktop}\FlatCAM"; Filename: "{app}\FlatCAM.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\FlatCAM.exe"; Description: "Launch FlatCAM"; Flags: nowait postinstall skipifsilent
