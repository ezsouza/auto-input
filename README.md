# AutoInput - Auto Clicker & Keyboard Macro

Aplicação Python com interface gráfica moderna para automatizar cliques do mouse e execução de sequências de teclado.

## 🚀 Funcionalidades

### 🖱️ Auto Click - Mouse
- ✅ Cliques automáticos configuráveis
- ✅ Intervalo personalizável (0.01s a 5s)
- ✅ Suporte para botões: Esquerdo, Direito e Meio
- ✅ Tipos de clique: Simples ou Duplo
- ✅ Número de repetições configurável (infinito ou específico)

### ⌨️ Auto Keyboard - Teclado
- ✅ Adicionar teclas individualmente por captura
- ✅ Reprodução automática de sequências de teclas
- ✅ Intervalo personalizável entre teclas (0.01s a 5s)
- ✅ **Segurar tecla pressionada** com duração customizável (0.1s a 10s)
- ✅ Suporte para teclas especiais (Enter, Shift, Ctrl, etc.)
- ✅ Número de repetições configurável (infinito ou específico)

### 🎮 Controle
- ✅ **Tecla F9 para PARAR todas as ações**
- ✅ Interface gráfica moderna com abas (CustomTkinter)
- ✅ Tema dark com botões arredondados
- ✅ Status em tempo real de todas as operações
- ✅ Ambas funcionalidades podem executar simultaneamente

## 📋 Requisitos

- Python 3.7+
- customtkinter
- pynput

## 🔧 Instalação

1. Clone ou baixe este repositório

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

## ▶️ Como Usar

### Executar a aplicação:
```bash
python main.py
```

### 🖱️ Auto Click (Aba Mouse):
1. Configure o intervalo entre cliques
2. Escolha o botão do mouse (Esquerdo/Direito/Meio)
3. Selecione o tipo de clique (Simples/Duplo)
4. Defina o número de repetições (0 = infinito)
5. Clique em "▶ Iniciar Auto Click"
6. Pressione **F9** para parar a qualquer momento

### ⌨️ Auto Keyboard (Aba Teclado):
1. Clique em "🎯 Adicionar Tecla"
2. Pressione a tecla que deseja adicionar
3. Repita para adicionar mais teclas à sequência
4. Configure o intervalo entre as teclas
5. (Opcional) Ative "Segurar tecla pressionada" e defina a duração
6. Defina o número de repetições (0 = infinito)
7. Clique em "▶ Executar Sequência"
8. Pressione **F9** para parar a qualquer momento

## ⚠️ Importante

- **Tecla de Emergência**: Pressione **F9** a qualquer momento para parar TODAS as ações
- Use com responsabilidade
- Alguns jogos e aplicações podem detectar automação
- Mantenha o controle sempre acessível

## 🏗️ Arquitetura

```
auto-click/
│
├── main.py              # Aplicação principal com interface gráfica
├── requirements.txt     # Dependências do projeto
└── README.md           # Documentação
```

### Componentes:

1. **AutoClickerApp**: moderna (CustomTkinter) com abas
   - Controle de mouse (pynput.mouse)
   - Controle de teclado (pynput.keyboard)
   - Threading para operações assíncronas

2. **Interface com Abas**:
   - `create_mouse_tab()`: Aba de Auto Click do mouse
   - `create_keyboard_tab()`: Aba de Auto Keyboard
   - Tema dark com botões arredondados (border-radius: 10-15px)
   - Design moderno e responsivo

3. **Funcionalidades de Mouse**:
   - `auto_click()`: Loop de cliques automáticos
   - Controle de botões, intervalos e repetições
   
4. **Funcionalidades de Teclado**:
   - `start_key_capture()`: Captura de teclas individuais
   - `auto_keyboard_press()`: Execução de sequências
   - Opção de segurar tecla pressionada
   - Listener global para captura de teclas

5. **Sistema de Parada**:
   -CustomTkinter**: Interface gráfica moderna com tema dark
- **pynput**: Controle de mouse e teclado (MouseController, KeyboardController, Listener)
- **threading**: Operações assíncronas e não-bloqueanteções simultânea
   - Thread-safe para múltiplas operações

## 🛠️ Tecnologias Utilizadas

- **Python 3**: Linguagem principal
- **tkinter**: Interface gráfica
- **pynput**: Controle de mouse e teclado
- **threading**: Operações assíncronas

## 📝 Licença

Projeto livre para uso educacional e pessoal.
