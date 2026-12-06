# Auto Clicker e Macro Keyboard

Aplicação Windows com interface gráfica moderna (CustomTkinter) para
automatizar cliques do mouse e sequências de teclado. Distribuída como
instalador `.exe` — **não é preciso ter Python** para usar.

## ⬇️ Download

[**› Baixar a última versão (AutoClicker-Setup.exe)**](https://github.com/ezsouza/auto-input/releases/latest)

Todas as versões: [github.com/ezsouza/auto-input/releases](https://github.com/ezsouza/auto-input/releases)

## 🚀 Funcionalidades

### 🖱️ Auto Click — Mouse
- Cliques automáticos configuráveis
- Intervalo personalizável (0.01s a 5s)
- Botões: Esquerdo, Direito e Meio
- Clique Simples ou Duplo
- Repetições configuráveis (infinito ou número específico)

### ⌨️ Auto Keyboard — Teclado
- Captura e reprodução de sequências de teclas
- Intervalo personalizável entre teclas (0.01s a 5s)
- **Segurar tecla pressionada** com duração customizável (0.1s a 10s)
- Suporte a teclas especiais (Enter, Shift, Ctrl, etc.)
- Repetições configuráveis (infinito ou número específico)

### 🎮 Controle
- **Tecla F9 para PARAR todas as ações**
- Interface moderna com abas e tema dark
- Status em tempo real
- Mouse e teclado podem rodar simultaneamente
- Bilíngue (pt-BR / en-US)
- **Verificação automática de atualizações** ao iniciar

---

## 📦 Instalação

### Opção A — Usuário final (recomendado)

1. Baixe o instalador **`AutoClicker-Setup.exe`** na
   [página de Releases](https://github.com/ezsouza/auto-input/releases/latest).
2. Execute o instalador. O assistente permite:
   - **Escolher a pasta de instalação**;
   - Instalar **só para você** (sem admin) ou **para todos** (com admin);
   - Criar **atalhos na Área de Trabalho e/ou Menu Iniciar**.
3. Abra o app pelo atalho criado.

> **Desinstalação:** _Configurações → Aplicativos_ (ou _Painel de Controle →
> Programas e Recursos_) → **Auto Clicker e Macro Keyboard** → Desinstalar.

### Opção B — A partir do código (desenvolvedores)

Requer **Python 3.10+**.

```bash
git clone https://github.com/ezsouza/auto-input.git
cd auto-input
python -m venv venv
venv\Scripts\activate          # Windows (PowerShell/CMD)
pip install -r requirements.txt
python main.py
```

---

## 🔄 Atualizações automáticas

Ao iniciar, o app consulta a última versão publicada em
[GitHub Releases](https://github.com/ezsouza/auto-input/releases). Se houver
uma versão mais nova, um aviso pergunta se deseja abrir a página de download.

A checagem roda em segundo plano, falha silenciosamente sem internet e pode
ser desativada em [`version.py`](version.py) (`UPDATE_CHECK_ENABLED = False`).

---

## ▶️ Como usar

Na aba **Auto Click**, ajuste o tempo entre cliques, escolha o botão e o tipo
de clique. Para fazer **10 cliques, esperar 10 segundos e repetir**, digite
**10** em **Cliques**, marque **Repetir lote até parar**, informe **10** em
**Pausa entre lotes (s)** e clique em **Iniciar**. A pausa começa após o
último clique do lote. **Parar** ou **F9** interrompe inclusive a espera.
Com a repetição desmarcada, o lote roda uma vez. A quantidade **0** mantém
os cliques contínuos.

**Auto Keyboard (aba Teclado):** adicione teclas por captura, defina intervalo
e (opcional) "segurar tecla" + duração e repetições → **▶ Executar**.
Pressione **F9** para parar.

## ⚠️ Importante

- **Tecla de emergência:** **F9** para parar TODAS as ações a qualquer momento.
- Use com responsabilidade. Alguns jogos/aplicações detectam automação.

---

## 🏗️ Arquitetura

```
auto-input/
├── main.py                  # Entry point (tema + inicialização)
├── version.py               # Versão e config de atualização
├── requirements.txt
├── translations.json        # Traduções pt-BR / en-US
│
├── core/                    # Lógica de automação
│   ├── auto_clicker.py
│   ├── auto_keyboard.py
│   ├── window_manager.py
│   └── updater.py           # Verificação de atualizações (GitHub Releases)
│
├── gui/                     # Interface (CustomTkinter)
│   ├── main_window.py
│   ├── mouse_tab.py · keyboard_tab.py
│   ├── menu_bar.py · dialogs.py
│   ├── window_selector.py · documentation_window.py
│
├── config/                  # Configurações (idioma, menus)
├── themes/                  # Tema modern_dark.json
│
└── packaging/               # Build do instalador (.exe) — ver packaging/README.md
    ├── assets/app.ico · app.png
    ├── AutoClicker.spec     # PyInstaller
    ├── installer.iss        # Inno Setup
    ├── version_info.txt
    └── build.ps1
```

## 🛠️ Gerar o instalador

Veja [`packaging/README.md`](packaging/README.md). Resumo:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build.ps1
```

Gera o app com PyInstaller, compila o instalador com Inno Setup e copia a
última versão para `AutoClicker-Setup.exe` na raiz.

## 🛠️ Tecnologias

- **Python 3** · **CustomTkinter** (UI) · **pynput** (mouse/teclado) ·
  **PyGetWindow** + **pywin32** (janelas) · **Pillow** (imagens)
- **PyInstaller** (empacotamento) · **Inno Setup** (instalador)

## 📝 Licença

Distribuído sob a licença **MIT** — veja [`LICENSE`](LICENSE).
Componentes de terceiros em [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
