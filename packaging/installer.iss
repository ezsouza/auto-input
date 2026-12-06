; ============================================================================
;  Auto Clicker e Macro Keyboard - Script do instalador (Inno Setup 6+)
;
;  Compile com:  ISCC.exe packaging\installer.iss
;  (depois de gerar dist\AutoClicker\ com o PyInstaller)
;  A versao pode ser sobrescrita: ISCC.exe /DMyAppVersion=1.2.0 ...
;
;  Recursos:
;   - Assistente para escolher o local de instalacao
;   - Desinstalador automatico, registrado no Painel de Controle
;     (Programas e Recursos) com o icone do app
;   - Atalhos opcionais na Area de Trabalho e no Menu Iniciar
; ============================================================================

#define MyAppName "Auto Clicker e Macro Keyboard"
#define MyAppShortName "AutoClicker"
; Pode ser sobrescrito por /DMyAppVersion=x.y.z (ver build.ps1)
#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
#define MyAppPublisher "AutoInput"
#define MyAppExeName "AutoClicker.exe"

[Setup]
#ifdef SignRelease
SignTool=release
SignedUninstaller=yes
#endif
; AppId identifica o produto de forma unica (NAO mude entre versoes -> permite upgrade/uninstall)
AppId={{B7A4F3C2-9E1D-4C8A-A6F2-5D3E1A9C7B40}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppPublisher}\{#MyAppShortName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
AllowNoIcons=yes

; Saida do instalador
OutputDir=output
OutputBaseFilename={#MyAppShortName}-Setup-{#MyAppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern

; Icone do assistente e do app (Painel de Controle / Adicionar e Remover Programas)
SetupIconFile=assets\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName}

; Licenca exibida no assistente
LicenseFile=..\LICENSE

; Instalacao por usuario (sem admin) ou para todos (com admin) - usuario escolhe
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog

; Suporte a 64-bit
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkablealone
Name: "startmenuicon"; Description: "{cm:CreateStartMenuIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkablealone

[Files]
; Copia toda a pasta gerada pelo PyInstaller (modo onedir)
Source: "..\dist\{#MyAppShortName}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
; Menu Iniciar (opcional via task)
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: startmenuicon
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"; Tasks: startmenuicon
; Area de Trabalho (opcional via task)
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
; Oferece abrir o app ao final da instalacao
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppName}}"; Flags: nowait postinstall skipifsilent

[CustomMessages]
brazilianportuguese.CreateStartMenuIcon=Criar atalhos no Menu Iniciar
english.CreateStartMenuIcon=Create Start Menu shortcuts
