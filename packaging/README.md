# packaging/ — Build do instalador

Ferramentas para gerar o instalador `.exe` do **Auto Clicker e Macro
Keyboard**, para que qualquer pessoa use o programa **sem ter Python**.

## Estrutura

```
packaging/
├── assets/
│   └── app.ico          # ícone do app (.exe, atalhos, instalador)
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

1. **Node.js 22+**, npm e **Python 3.13** — a `venv/` do projeto serve.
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

## Assinatura para distribuição no Windows

Para a candidatura à SignPath Foundation, execute o workflow **Windows release candidate** na revisão escolhida. Ele gera os artefatos sem assinatura e identifica o commit no nome do pacote. O envio à SignPath depende de aprovação e configuração do projeto. O escopo solicitado cobre o executável do Studio e o instalador. As bibliotecas de terceiros mantêm as assinaturas de seus fornecedores. Consulte a [Code signing policy](../CODE_SIGNING.md).

### Build local com certificado próprio

O Controle Inteligente de Aplicativos avalia também o executável instalado e
as bibliotecas que ele carrega. Para distribuir pelo GitHub, use um certificado
de assinatura de código de uma autoridade confiável pelo Windows. O comando
abaixo usa o certificado e a chave privada disponíveis em
`Cert:\CurrentUser\My`. Execute em um terminal com o `signtool.exe` do Windows SDK
no PATH e substitua o texto entre aspas pela impressão digital do certificado.

```powershell
.\packaging\build.ps1 -SigningThumbprint "IMPRESSAO_DIGITAL_DE_40_CARACTERES"
```

O build preserva assinaturas válidas dos fornecedores, assina os arquivos
`.exe`, `.dll` e `.pyd` sem assinatura e verifica os arquivos recém-assinados.
O Inno Setup assina o instalador, suas cópias temporárias e o desinstalador.
A assinatura usa SHA-256 e carimbo de tempo. O build sem o parâmetro gera um
instalador local de teste que pode ser bloqueado pelo Windows.
[Orientação da Microsoft sobre assinatura para o Controle Inteligente de Aplicativos](https://learn.microsoft.com/windows/apps/develop/smart-app-control/code-signing-for-smart-app-control)

## Publicar uma atualização

O app verifica atualizações via **GitHub Releases** ao iniciar
(ver [`../core/updater.py`](../core/updater.py)). Para lançar uma nova versão:

1. Atualize `__version__` em [`../version.py`](../version.py) (e `version_info.txt`).
2. Gere o instalador com `build.ps1 -SigningThumbprint` e a impressão digital do certificado.
3. Crie uma **Release** na seção **Releases** deste repositório com a tag
   `v<versão>` e anexe o `AutoClicker-Setup-<versão>.exe`.

4. Publique a release estável como **Latest**, com o instalador assinado já anexado. O Studio consulta o GitHub ao abrir, a cada seis horas e pelo botão **Buscar atualizações** em **Preferências**.

Para uma atualização opcional, mantenha o mínimo de suporte atual. Para tornar uma correção obrigatória, após publicar o instalador altere `minimum_version` em [update-policy.json](update-policy.json) na branch padrão para a primeira versão que contém a correção. Use `security` em `reason` para segurança ou `maintenance` para outros encerramentos de suporte. Mantenha esse mínimo nas releases opcionais seguintes para quem pular versões. O mínimo deve corresponder a uma versão já distribuída.

O aviso obrigatório interrompe as automações nas instalações abaixo do mínimo e exige instalar a atualização para retomá-las. O Studio guarda a última atualização conhecida no perfil local do Windows. Uma instalação precisa chegar ao GitHub ao menos uma vez para descobrir uma nova exigência. O botão **Baixar instalador** abre o download oficial no navegador. Execute o instalador para concluir o upgrade.

## Passos manuais (sem `build.ps1`)

```powershell
npm --prefix frontend ci
npm --prefix frontend run build
venv\Scripts\python.exe -m PyInstaller packaging\AutoClicker.spec --noconfirm --clean
& "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe" /DMyAppVersion=1.0.0 packaging\installer.iss
```

## Observações

- Empacotado em modo **onedir** (`.exe` + `_internal/`), de início rápido;
  o instalador junta tudo num único `Setup.exe`.
- Os perfis e preferências são gravados em `%LOCALAPPDATA%\AutoInput`.
- O `AppId` (GUID) em `installer.iss` identifica o produto para
  upgrades/desinstalação. **Não altere** entre versões.
