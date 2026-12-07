# AutoInput Studio

Aplicação Windows da **4S Base**, com interface React integrada ao WebView2 para
automatizar cliques do mouse e sequências de teclado. Distribuída como
instalador `.exe` — **não é preciso ter Python** para usar.

## ⬇️ Download

[Code signing policy](CODE_SIGNING.md) · A versão 1.1.0 aguarda assinatura para distribuição no Windows.

[**› Baixar a última versão (AutoClicker-Setup.exe)**](../../releases/latest)

Todas as versões: [Histórico de releases](../../releases)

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
- **F9 pausa as automações e libera o cursor. F8 continua a execução.**
- Navegação lateral para mouse, teclado e perfis, com temas claro e escuro
- Quando o Studio dá foco à janela de destino ao iniciar uma execução, ele se minimiza e abre o monitor flutuante. Minimizar manualmente durante a execução também abre o monitor. Restaurar ou maximizar o Studio recolhe o monitor. O ícone de duas janelas permite entrar nesse modo com a execução parada.
- O gráfico mostra os últimos 4,8 segundos de mouse e teclado. Ao lado de cada pulso aparece o intervalo entre envios ou a duração da pausa em andamento. **Detalhes** mostra os demais tempos por canal.
- O monitor mostra os cliques enviados no último segundo, o total enviado, os lotes e as sequências de teclado concluídas. Mouse e teclado indicam separadamente quando estão aguardando foco ou quando o destino foi fechado.
- Fechar o monitor mantém a execução. **Parar tudo** encerra os dois canais. **Iniciar novamente** repete a última configuração desde o começo. **Parar e editar** abre a configuração do canal escolhido no Studio.
- Mouse e teclado podem rodar simultaneamente
- Interface em português, inglês e espanhol
- **Verificação automática de atualizações** ao iniciar

---

## 📦 Instalação

### Opção A — Usuário final (recomendado)

1. Baixe o instalador **`AutoClicker-Setup.exe`** na
   [página de Releases](../../releases/latest).
2. Execute o instalador. O assistente permite:
   - **Escolher a pasta de instalação**;
   - Instalar **só para você** (sem admin) ou **para todos** (com admin);
   - Criar **atalhos na Área de Trabalho e/ou Menu Iniciar**.
3. Abra o app pelo atalho criado. A interface do Studio requer o Microsoft Edge WebView2 Runtime.

> **Desinstalação:** _Configurações → Aplicativos_ (ou _Painel de Controle →
> Programas e Recursos_) → **Auto Clicker e Macro Keyboard** → Desinstalar.

### Opção B — A partir do código (desenvolvedores)

Requer **Python 3.11+**, **Node.js 22+** e o Microsoft Edge WebView2 Runtime.

Clone este repositório usando o endereço HTTPS disponível no botão **Code** do GitHub. Na pasta do projeto, execute:

```powershell
python -m venv venv
venv\Scripts\activate          # Windows (PowerShell/CMD)
pip install -r requirements.txt
npm --prefix frontend ci
npm --prefix frontend run build
python main.py
```

---

## 🔄 Atualizações automáticas

O Studio consulta as [releases estáveis](../../releases) ao abrir e a cada seis horas. **Preferências → Buscar atualizações** verifica na hora. Quando há um instalador novo, o aviso de download fica disponível enquanto você usa a versão atual. Se a versão instalada estiver abaixo do mínimo de suporte publicado pelo projeto, o Studio interrompe as automações até a instalação da atualização. A política e o processo de publicação estão no [guia de distribuição](packaging/README.md).

---

## ▶️ Como usar

Na navegação lateral, abra **Auto clique** e escolha **Contínuo**, **Quantidade** ou **Personalizado**. Configure o destino e use **Iniciar execução**. O painel lateral mostra a prévia do intervalo configurado. **F9** interrompe as automações nas duas abas.

Para clicar em locais específicos, escolha uma janela em **Destino** e use **Marcar área**. Arraste sobre a janela ou marque um ponto. A sequência percorre as áreas na ordem de seleção. No Roblox, a execução exige que a janela esteja em primeiro plano.

Para manter o mouse dentro da área de cada clique, ative **Travar cursor na área**. Ao iniciar, confirme **Travar e iniciar**. **F9** pausa e libera o cursor, inclusive entre lotes. **F8** retoma a execução e a trava quando o destino estiver ativo. Se a janela perder o foco durante a trava, o Studio libera o cursor.

Em **Macro de teclado**, use **Capturar tecla** para montar a sequência, defina o intervalo, as repetições e a duração de pressão. Em **Salvar como perfil**, escolha **Auto clique**, **Macro de teclado** ou **Mouse e teclado**. **Perfis** permite filtrar por tipo. Carregar um perfil individual abre a tela correspondente e preserva a configuração da outra automação. Os perfis anteriores que contêm as duas configurações aparecem como **Mouse e teclado**.

Em **Perfis**, use **Editar**, **Renomear** ou **Excluir** para gerenciar um perfil. A exclusão pede confirmação. Para combinar dois perfis salvos, escolha **Executar mouse e teclado** e selecione cada configuração.

Depois de carregar um perfil, altere a configuração e clique em **Salvar alterações** no cartão **Perfil atual**. Em perfis combinados, o Studio salva os canais modificados que pertencem àquele perfil. Para criar uma cópia com outro nome, use **Salvar como…**.

Use **Iniciar ambos** para executar o mouse e o teclado juntos após configurar a sequência de teclas. A barra lateral mostra o perfil carregado e o estado de execução de cada automação. **F9** para as duas. Também é possível importar e exportar configurações JSON.

Na barra superior ou em **Preferências**, selecione **Sistema** para acompanhar o Windows, **Claro** ou **Escuro**. Em **Preferências**, os botões com bandeiras alternam entre português, inglês e espanhol. O Studio guarda as escolhas para a próxima abertura.

## ⚠️ Importante

- **F9** suspende os dois canais a qualquer momento. A entrada automática também pausa quando seu destino é a interface do Studio, incluindo o monitor. O mouse e o teclado físicos continuam disponíveis.
- Use com responsabilidade. Alguns jogos/aplicações detectam automação.

---

## Arquitetura

- `frontend/` contém a interface React e o símbolo do Studio.
- `desktop/` conecta a interface ao Windows e exibe o seletor de áreas.
- `core/` contém as automações, perfis SQLite e a consulta de atualizações.
- `packaging/` gera o executável e o instalador para Windows.

## 🛠️ Gerar o instalador

Veja [`packaging/README.md`](packaging/README.md). Resumo:

```powershell
powershell -ExecutionPolicy Bypass -File packaging\build.ps1
```

Gera o app com PyInstaller, compila o instalador com Inno Setup e copia a
última versão para `AutoClicker-Setup.exe` na raiz.

## 🛠️ Tecnologias

- **Python 3** · **React e WebView2** (interface) · **pynput** (mouse/teclado) ·
  **PyGetWindow** + **pywin32** (janelas)
- **PyInstaller** (empacotamento) · **Inno Setup** (instalador)

## 📝 Licença

Distribuído sob a licença **MIT** — veja [`LICENSE`](LICENSE).
Componentes de terceiros em [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
