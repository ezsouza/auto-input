# packaging/ — Build do instalador

Ferramentas para gerar o instalador `.exe` do **Auto Clicker e Macro
Keyboard**, para que qualquer pessoa use o programa **sem ter Python**.

## Estrutura

```
packaging/
├── assets/
│   ├── app.ico          # ícone do app (.exe, atalhos, instalador)
│   └── app.png          # versão PNG do ícone
├── AutoClicker.spec     # config do PyInstaller (recursos embutidos)
├── version_info.txt     # metadados de versão do .exe
├── installer.iss        # script do Inno Setup (instala/desinstala/atalhos)
├── build.ps1            # orquestra todo o processo
└── README.md            # este arquivo
```

> A versão é definida em [`../version.py`](../version.py) (`__version__`).
> O `build.ps1` lê esse valor e repassa ao Inno Setup automaticamente.
> Mantenha `version_info.txt` em sincronia ao subir a versão.

## Pré-requisitos (apenas na máquina que compila)

1. **Python 3.13** — a `venv/` do projeto serve.
2. **PyInstaller** — instalado automaticamente pelo `build.ps1`.
3. **Inno Setup 6+** — instale uma vez:
   ```powershell
   winget install JRSoftware.InnoSetup
   ```

## Gerar o instalador

A partir da **raiz do projeto**:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build.ps1
```

Saídas:
- `dist\AutoClicker\` — app empacotado (onedir);
- `packaging\output\AutoClicker-Setup-<versão>.exe` — instalador (para teste);
- `AutoClicker-Setup.exe` (na raiz) — cópia da última versão.

Recompilar só o instalador (sem reempacotar o app): adicione `-SkipBuild`.

## Publicar uma atualização

O app verifica atualizações via **GitHub Releases** ao iniciar
(ver [`../core/updater.py`](../core/updater.py)). Para lançar uma nova versão:

1. Atualize `__version__` em [`../version.py`](../version.py) (e `version_info.txt`).
2. Rode `build.ps1`.
3. Crie uma **Release** em `github.com/ezsouza/auto-input` com a tag
   `v<versão>` e anexe o `AutoClicker-Setup-<versão>.exe`.

Os usuários verão o aviso de atualização no próximo início do app.

## Passos manuais (sem `build.ps1`)

```powershell
venv\Scripts\python.exe -m PyInstaller packaging\AutoClicker.spec --noconfirm --clean
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" /DMyAppVersion=1.0.0 packaging\installer.iss
```

## Observações

- Empacotado em modo **onedir** (`.exe` + `_internal/`), de início rápido;
  o instalador junta tudo num único `Setup.exe`.
- `config/`, `themes/` e `translations.json` são embutidos. Se instalar em
  *Arquivos de Programas* (todos os usuários), salvar configurações pelo app
  exige admin. Para uso pessoal, escolha *"somente para mim"* no assistente.
- O `AppId` (GUID) em `installer.iss` identifica o produto para
  upgrades/desinstalação. **Não altere** entre versões.
