[Setup]
AppId=RandicorPriceExplainer
AppName=Randicor Price Change Explainer
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\RandicorPriceExplainer
DefaultGroupName=Randicor Price Change Explainer
UninstallDisplayIcon={app}\RandicorPriceExplainer.exe
OutputDir=..\installer_output
OutputBaseFilename=RandicorPriceExplainer_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
SetupLogging=yes

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "..\dist\RandicorPriceExplainer\RandicorPriceExplainer.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\dist\RandicorPriceExplainer\_internal\*"; DestDir: "{app}\_internal"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\dist\RandicorPriceExplainer\outputs\ai_context\*.json"; DestDir: "{app}\outputs\ai_context"; Flags: ignoreversion
Source: "..\dist\RandicorPriceExplainer\.env.example"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Randicor Price Change Explainer"; Filename: "{app}\RandicorPriceExplainer.exe"; WorkingDir: "{app}"
Name: "{group}\Uninstall Randicor Price Change Explainer"; Filename: "{uninstallexe}"
Name: "{userdesktop}\Randicor Price Change Explainer"; Filename: "{app}\RandicorPriceExplainer.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\RandicorPriceExplainer.exe"; Description: "Launch Randicor Price Change Explainer"; Flags: nowait postinstall skipifsilent
