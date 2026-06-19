<#
.SYNOPSIS
    Compila o Auto Clicker e Macro Keyboard em um instalador .exe do Windows.

.DESCRIPTION
    Passos executados:
      1. Le a versao em version.py (fonte unica da verdade)
      2. Empacota o app com PyInstaller -> dist\AutoClicker\AutoClicker.exe
      3. Compila o instalador com Inno Setup
         -> packaging\Output\AutoClicker-Setup-x.x.x.exe
      4. Copia a ultima versao do instalador para a raiz do projeto
         -> AutoClicker-Setup.exe

    O instalador final permite escolher o local de instalacao, registra o
    desinstalador no Painel de Controle e cria atalhos opcionais.

.PARAMETER SkipBuild
    Pula o PyInstaller e apenas (re)compila o instalador Inno Setup.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File packaging\build.ps1
#>
[CmdletBinding()]
param(
    [switch]$SkipBuild
)

$ErrorActionPreference = "Stop"

# Raiz do projeto = pasta acima deste script
$Root = Split-Path -Parent $PSScriptRoot
$Packaging = $PSScriptRoot
Set-Location $Root

Write-Host "==> Projeto: $Root" -ForegroundColor Cyan

# --- Versao (lida de version.py) ---
$Version = "1.0.0"
$verMatch = Select-String -Path (Join-Path $Root "version.py") -Pattern '__version__\s*=\s*"([^"]+)"'
if ($verMatch) { $Version = $verMatch.Matches[0].Groups[1].Value }
Write-Host "==> Versao: $Version" -ForegroundColor Cyan

# --- Resolver o Python (prefere a venv do projeto) ---
$Py = Join-Path $Root "venv\Scripts\python.exe"
if (-not (Test-Path $Py)) {
    Write-Host "venv nao encontrada; usando 'python' do PATH." -ForegroundColor Yellow
    $Py = "python"
}
Write-Host "==> Python: $Py" -ForegroundColor Cyan

if (-not $SkipBuild) {
    # --- Dependencias de build ---
    Write-Host "==> Instalando dependencias (requirements + pyinstaller)..." -ForegroundColor Cyan
    & $Py -m pip install --upgrade pip
    & $Py -m pip install -r (Join-Path $Root "requirements.txt")
    & $Py -m pip install pyinstaller

    if (-not (Test-Path (Join-Path $Packaging "assets\app.ico"))) {
        throw "Icone ausente: packaging\assets\app.ico"
    }

    # --- PyInstaller ---
    Write-Host "==> Empacotando com PyInstaller..." -ForegroundColor Cyan
    & $Py -m PyInstaller (Join-Path $Packaging "AutoClicker.spec") --noconfirm --clean
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller falhou (exit $LASTEXITCODE)" }

    $ExePath = Join-Path $Root "dist\AutoClicker\AutoClicker.exe"
    if (-not (Test-Path $ExePath)) { throw "Executavel nao gerado: $ExePath" }
    Write-Host "==> OK: $ExePath" -ForegroundColor Green
}

# --- Inno Setup ---
Write-Host "==> Procurando o Inno Setup (ISCC.exe)..." -ForegroundColor Cyan
$Iscc = $null
$candidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles}\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
)
foreach ($c in $candidates) {
    if ($c -and (Test-Path $c)) { $Iscc = $c; break }
}
if (-not $Iscc) {
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $Iscc = $cmd.Source }
}
if (-not $Iscc) {
    Write-Host "Inno Setup nao encontrado." -ForegroundColor Red
    Write-Host "Instale com:  winget install JRSoftware.InnoSetup" -ForegroundColor Yellow
    Write-Host "Depois rode novamente (pode usar -SkipBuild)." -ForegroundColor Yellow
    throw "ISCC.exe ausente."
}
Write-Host "==> Inno Setup: $Iscc" -ForegroundColor Cyan

# Passa a versao para o instalador (override do #define)
& $Iscc "/DMyAppVersion=$Version" (Join-Path $Packaging "installer.iss")
if ($LASTEXITCODE -ne 0) { throw "Inno Setup falhou (exit $LASTEXITCODE)" }

$Output = Join-Path $Packaging "output"
$SetupExe = Join-Path $Output "AutoClicker-Setup-$Version.exe"
if (-not (Test-Path $SetupExe)) {
    # fallback: pega o .exe mais recente em Output
    $SetupExe = Get-ChildItem $Output -Filter *.exe |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1 -ExpandProperty FullName
}

# --- Copia a ultima versao para a raiz do projeto ---
$RootExe = Join-Path $Root "AutoClicker-Setup.exe"
Copy-Item $SetupExe $RootExe -Force

Write-Host ""
Write-Host "==> Instalador (teste):    $SetupExe" -ForegroundColor Green
Write-Host "==> Ultima versao (raiz):  $RootExe" -ForegroundColor Green
