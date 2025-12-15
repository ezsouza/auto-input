"""
Auto Clicker e Macro Keyboard
Aplicação para automatizar cliques do mouse e gravação de teclas
"""
import customtkinter as ctk
from tkinter import messagebox
import threading
import time
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, Controller as KeyboardController, Listener as KeyboardListener

# Configurar tema e modo de cor
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AutoClickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AutoInput")
        self.root.geometry("700x750")
        
        # Centralizar janela
        self.root.update_idletasks()
        width = 700
        height = 750
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        
        # Controladores
        self.mouse_controller = MouseController()
        self.keyboard_controller = KeyboardController()
        
        # Estados
        self.is_clicking = False
        self.is_auto_keyboard = False
        self.is_capturing_key = False
        self.keyboard_keys = []  # Lista de teclas para repetir
        self.click_thread = None
        self.keyboard_thread = None
        self.stop_key = Key.f9  # Tecla para parar (F9)
        
        # Listener de teclado para stop
        self.listener = KeyboardListener(on_press=self.on_key_press)
        self.listener.start()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Header
        header = ctk.CTkLabel(
            self.root,
            text="Auto Clicker & Keyboard Macro",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        header.pack(pady=(20, 10))
        
        # Criar TabView
        self.tabview = ctk.CTkTabview(self.root, width=650, height=600, corner_radius=15)
        self.tabview.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Adicionar abas
        self.tab_mouse = self.tabview.add("🖱️ Auto Click")
        self.tab_keyboard = self.tabview.add("⌨️ Auto Keyboard")
        
        # Criar conteúdo das abas
        self.create_mouse_tab()
        self.create_keyboard_tab()
        
        # Footer com informações
        self.create_footer()
    
    def create_mouse_tab(self):
        """Cria a aba de Auto Clicker do Mouse"""
        # Frame principal com scroll
        mouse_frame = ctk.CTkScrollableFrame(self.tab_mouse, fg_color="transparent")
        mouse_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Seção: Configurações
        config_label = ctk.CTkLabel(mouse_frame, text="⚙️ Configurações", font=ctk.CTkFont(size=16, weight="bold"))
        config_label.pack(pady=(0, 15))
        
        # Intervalo
        interval_frame = ctk.CTkFrame(mouse_frame, fg_color="transparent")
        interval_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(interval_frame, text="Intervalo (segundos):", font=ctk.CTkFont(size=13)).pack(side="left", padx=5)
        self.click_interval = ctk.CTkSlider(interval_frame, from_=0.01, to=5.0, width=200, command=self.update_interval_label)
        self.click_interval.set(1.0)
        self.click_interval.pack(side="left", padx=10)
        self.interval_label = ctk.CTkLabel(interval_frame, text="1.00s", font=ctk.CTkFont(size=13, weight="bold"))
        self.interval_label.pack(side="left", padx=5)
        
        # Botão do mouse
        button_frame = ctk.CTkFrame(mouse_frame, fg_color="transparent")
        button_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(button_frame, text="Botão do Mouse:", font=ctk.CTkFont(size=13)).pack(side="left", padx=5)
        self.mouse_button = ctk.CTkComboBox(button_frame, values=["Esquerdo", "Direito", "Meio"], width=150, state="readonly")
        self.mouse_button.set("Esquerdo")
        self.mouse_button.pack(side="left", padx=10)
        
        # Tipo de clique
        type_frame = ctk.CTkFrame(mouse_frame, fg_color="transparent")
        type_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(type_frame, text="Tipo de Clique:", font=ctk.CTkFont(size=13)).pack(side="left", padx=5)
        self.click_type = ctk.CTkComboBox(type_frame, values=["Simples", "Duplo"], width=150, state="readonly")
        self.click_type.set("Simples")
        self.click_type.pack(side="left", padx=10)
        
        # Repetições
        repeat_frame = ctk.CTkFrame(mouse_frame, fg_color="transparent")
        repeat_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(repeat_frame, text="Repetições (0 = infinito):", font=ctk.CTkFont(size=13)).pack(side="left", padx=5)
        self.click_count = ctk.CTkEntry(repeat_frame, width=100, placeholder_text="0")
        self.click_count.insert(0, "0")
        self.click_count.pack(side="left", padx=10)
        
        # Botões de controle
        btn_frame = ctk.CTkFrame(mouse_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        self.btn_click = ctk.CTkButton(
            btn_frame,
            text="▶ Iniciar Auto Click",
            command=self.toggle_clicking,
            width=180,
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_click.pack(side="left", padx=5)
        
        self.btn_stop_click = ctk.CTkButton(
            btn_frame,
            text="⏹ STOP",
            command=self.stop_clicking,
            width=100,
            height=40,
            corner_radius=10,
            fg_color="#dc2626",
            hover_color="#b91c1c",
            font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled"
        )
        self.btn_stop_click.pack(side="left", padx=5)
        
        # Status
        self.click_status = ctk.CTkLabel(
            mouse_frame,
            text="⏸ Status: Parado",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ef4444"
        )
        self.click_status.pack(pady=10)
    
    def create_keyboard_tab(self):
        """Cria a aba de Auto Keyboard"""
        # Frame principal com scroll
        keyboard_frame = ctk.CTkScrollableFrame(self.tab_keyboard, fg_color="transparent")
        keyboard_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Seção: Adicionar Teclas
        add_label = ctk.CTkLabel(keyboard_frame, text="➕ Adicionar Teclas", font=ctk.CTkFont(size=16, weight="bold"))
        add_label.pack(pady=(0, 15))
        
        # Botões de ação
        action_frame = ctk.CTkFrame(keyboard_frame, fg_color="transparent")
        action_frame.pack(pady=10)
        
        self.btn_capture_key = ctk.CTkButton(
            action_frame,
            text="🎯 Adicionar Tecla",
            command=self.start_key_capture,
            width=150,
            height=35,
            corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_capture_key.pack(side="left", padx=5)
        
        self.btn_clear_keys = ctk.CTkButton(
            action_frame,
            text="🗑 Limpar Tudo",
            command=self.clear_keys,
            width=120,
            height=35,
            corner_radius=10,
            fg_color="#dc2626",
            hover_color="#b91c1c",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_clear_keys.pack(side="left", padx=5)
        
        # Status de captura
        self.capture_status = ctk.CTkLabel(
            keyboard_frame,
            text="✅ Pronto para adicionar teclas",
            font=ctk.CTkFont(size=13),
            text_color="#3b82f6"
        )
        self.capture_status.pack(pady=5)
        
        # Lista de teclas
        list_label = ctk.CTkLabel(keyboard_frame, text="📋 Teclas Adicionadas:", font=ctk.CTkFont(size=14, weight="bold"))
        list_label.pack(pady=(15, 5))
        
        self.keys_textbox = ctk.CTkTextbox(keyboard_frame, height=100, corner_radius=10, font=ctk.CTkFont(size=12))
        self.keys_textbox.pack(fill="x", padx=5, pady=5)
        self.keys_textbox.configure(state="disabled")
        
        # Seção: Configurações
        config_label = ctk.CTkLabel(keyboard_frame, text="⚙️ Configurações", font=ctk.CTkFont(size=16, weight="bold"))
        config_label.pack(pady=(20, 10))
        
        # Intervalo entre teclas
        interval_frame = ctk.CTkFrame(keyboard_frame, fg_color="transparent")
        interval_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(interval_frame, text="Intervalo entre teclas (s):", font=ctk.CTkFont(size=13)).pack(side="left", padx=5)
        self.keyboard_interval = ctk.CTkSlider(interval_frame, from_=0.01, to=5.0, width=200, command=self.update_keyboard_interval_label)
        self.keyboard_interval.set(0.1)
        self.keyboard_interval.pack(side="left", padx=10)
        self.keyboard_interval_label = ctk.CTkLabel(interval_frame, text="0.10s", font=ctk.CTkFont(size=13, weight="bold"))
        self.keyboard_interval_label.pack(side="left", padx=5)
        
        # Opção de duração customizada
        self.use_custom_press = ctk.BooleanVar(value=False)
        custom_frame = ctk.CTkFrame(keyboard_frame, fg_color="transparent")
        custom_frame.pack(fill="x", pady=5)
        
        self.custom_press_checkbox = ctk.CTkCheckBox(
            custom_frame,
            text="Segurar tecla pressionada:",
            variable=self.use_custom_press,
            command=self.toggle_custom_press,
            font=ctk.CTkFont(size=13)
        )
        self.custom_press_checkbox.pack(side="left", padx=5)
        
        self.press_duration = ctk.CTkSlider(custom_frame, from_=0.1, to=10.0, width=200, command=self.update_press_duration_label, state="disabled")
        self.press_duration.set(1.0)
        self.press_duration.pack(side="left", padx=10)
        self.press_duration_label = ctk.CTkLabel(custom_frame, text="1.00s", font=ctk.CTkFont(size=13), text_color="gray50")
        self.press_duration_label.pack(side="left", padx=5)
        
        # Repetições
        repeat_frame = ctk.CTkFrame(keyboard_frame, fg_color="transparent")
        repeat_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(repeat_frame, text="Repetir sequência (0 = infinito):", font=ctk.CTkFont(size=13)).pack(side="left", padx=5)
        self.keyboard_count = ctk.CTkEntry(repeat_frame, width=100, placeholder_text="0")
        self.keyboard_count.insert(0, "0")
        self.keyboard_count.pack(side="left", padx=10)
        
        # Botões de controle
        btn_frame = ctk.CTkFrame(keyboard_frame, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        self.btn_keyboard = ctk.CTkButton(
            btn_frame,
            text="▶ Executar Sequência",
            command=self.toggle_auto_keyboard,
            width=180,
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_keyboard.pack(side="left", padx=5)
        
        self.btn_stop_keyboard = ctk.CTkButton(
            btn_frame,
            text="⏹ STOP",
            command=self.stop_auto_keyboard,
            width=100,
            height=40,
            corner_radius=10,
            fg_color="#dc2626",
            hover_color="#b91c1c",
            font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled"
        )
        self.btn_stop_keyboard.pack(side="left", padx=5)
        
        # Status
        self.keyboard_status = ctk.CTkLabel(
            keyboard_frame,
            text="⏸ Status: Parado",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#ef4444"
        )
        self.keyboard_status.pack(pady=10)
    
    def create_footer(self):
        """Cria o rodapé com informações"""
        footer_frame = ctk.CTkFrame(self.root, corner_radius=10, fg_color="#1e293b")
        footer_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        info_text = "⚠️ Tecla de PARADA GLOBAL: F9 | Pressione F9 para parar TODAS as ações"
        info_label = ctk.CTkLabel(
            footer_frame,
            text=info_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#fbbf24"
        )
        info_label.pack(pady=10)
    
    def update_interval_label(self, value):
        self.interval_label.configure(text=f"{float(value):.2f}s")
    
    def update_keyboard_interval_label(self, value):
        self.keyboard_interval_label.configure(text=f"{float(value):.2f}s")
    
    def update_press_duration_label(self, value):
        self.press_duration_label.configure(text=f"{float(value):.2f}s")
    
    def toggle_custom_press(self):
        """Habilita/desabilita a customização da duração de pressão"""
        if self.use_custom_press.get():
            self.press_duration.configure(state="normal")
            self.press_duration_label.configure(text_color="white")
        else:
            self.press_duration.configure(state="disabled")
            self.press_duration_label.configure(text_color="gray50")
    
    def on_key_press(self, key):
        """Listener para tecla de parada"""
        if key == self.stop_key:
            self.stop_all()
        elif self.is_capturing_key:
            # Captura a tecla para Auto Keyboard
            self.capture_key(key)
    
    def get_key_name(self, key):
        """Retorna o nome da tecla"""
        try:
            if hasattr(key, 'char') and key.char:
                return key.char
            else:
                return str(key).replace('Key.', '')
        except:
            return str(key)
    
    def toggle_clicking(self):
        """Inicia ou para o auto clicker"""
        if not self.is_clicking:
            self.is_clicking = True
            self.btn_click.configure(text="⏸ Pausar", state="disabled")
            self.btn_stop_click.configure(state="normal")
            self.click_status.configure(text="▶️ Status: Executando...", text_color="#10b981")
            self.click_thread = threading.Thread(target=self.auto_click, daemon=True)
            self.click_thread.start()
        else:
            self.is_clicking = False
    
    def stop_clicking(self):
        """Para o auto clicker"""
        self.is_clicking = False
    
    def auto_click(self):
        """Executa o loop de auto clicker"""
        interval = self.click_interval.get()
        button_name = self.mouse_button.get()
        click_type_name = self.click_type.get()
        count = int(self.click_count.get())
        
        # Determina o botão do mouse
        button_map = {
            "Esquerdo": Button.left,
            "Direito": Button.right,
            "Meio": Button.middle
        }
        button = button_map[button_name]
        
        # Determina o número de cliques
        clicks = 2 if click_type_name == "Duplo" else 1
        
        # Loop de cliques
        executed = 0
        while self.is_clicking:
            if count > 0 and executed >= count:
                break
            
            self.mouse_controller.click(button, clicks)
            executed += 1
            time.sleep(interval)
        
        self.is_clicking = False
        self.root.after(0, self.update_click_stopped)
    
    def update_click_stopped(self):
        """Atualiza UI quando clicker para"""
        self.btn_click.configure(text="▶ Iniciar Auto Click", state="normal")
        self.btn_stop_click.configure(state="disabled")
        self.click_status.configure(text="⏸ Status: Parado", text_color="#ef4444")
    
    def start_key_capture(self):
        """Inicia o modo de captura de tecla"""
        self.is_capturing_key = True
        self.btn_capture_key.configure(text="⏳ Pressione uma tecla...", state="disabled")
        self.capture_status.configure(text="⏳ Aguardando tecla... (pressione qualquer tecla)", text_color="#fbbf24")
    
    def capture_key(self, key):
        """Captura a tecla pressionada e adiciona à lista"""
        self.is_capturing_key = False
        
        # Adiciona a tecla à lista
        self.keyboard_keys.append(key)
        
        # Obtém o nome da tecla para exibição
        key_name = self.get_key_name(key)
        
        # Atualiza a UI na thread principal
        self.root.after(0, self._add_key_to_list, key_name)
    
    def _add_key_to_list(self, key_name):
        """Adiciona a tecla capturada à lista"""
        self.keys_textbox.configure(state="normal")
        current_text = self.keys_textbox.get("1.0", "end-1c")
        if current_text:
            self.keys_textbox.insert("end", f", {key_name}")
        else:
            self.keys_textbox.insert("end", key_name)
        self.keys_textbox.configure(state="disabled")
        
        self.btn_capture_key.configure(text="🎯 Adicionar Tecla", state="normal")
        self.capture_status.configure(text=f"✅ Tecla '{key_name}' adicionada! Total: {len(self.keyboard_keys)}", text_color="#10b981")
        
        # Voltar ao status normal após 2 segundos
        self.root.after(2000, lambda: self.capture_status.configure(text="✅ Pronto para adicionar teclas", text_color="#3b82f6"))
    
    def clear_keys(self):
        """Limpa todas as teclas adicionadas"""
        self.keyboard_keys.clear()
        self.keys_textbox.configure(state="normal")
        self.keys_textbox.delete("1.0", "end")
        self.keys_textbox.configure(state="disabled")
        self.capture_status.configure(text="🗑️ Lista limpa! Pronto para adicionar teclas", text_color="#3b82f6")
    
    def toggle_auto_keyboard(self):
        """Inicia a execução da sequência de teclas"""
        if not self.is_auto_keyboard:
            if not self.keyboard_keys:
                messagebox.showwarning("⚠️ Aviso", "Adicione pelo menos uma tecla primeiro!")
                return
            
            self.is_auto_keyboard = True
            self.btn_keyboard.configure(text="⏸ Pausar", state="disabled")
            self.btn_stop_keyboard.configure(state="normal")
            self.keyboard_status.configure(text=f"▶️ Status: Executando {len(self.keyboard_keys)} tecla(s)...", text_color="#10b981")
            self.keyboard_thread = threading.Thread(target=self.auto_keyboard_press, daemon=True)
            self.keyboard_thread.start()
    
    def stop_auto_keyboard(self):
        """Para o auto keyboard"""
        self.is_auto_keyboard = False
    
    def auto_keyboard_press(self):
        """Executa a repetição da sequência de teclas"""
        interval = self.keyboard_interval.get()
        count = int(self.keyboard_count.get() or "0")
        use_custom = self.use_custom_press.get()
        press_time = self.press_duration.get() if use_custom else 0
        
        executed = 0
        while self.is_auto_keyboard:
            if count > 0 and executed >= count:
                break
            
            # Executa cada tecla da sequência
            for key in self.keyboard_keys:
                if not self.is_auto_keyboard:
                    break
                
                try:
                    # Pressiona a tecla
                    if hasattr(key, 'char') and key.char:
                        self.keyboard_controller.press(key.char)
                    else:
                        self.keyboard_controller.press(key)
                    
                    # Se usar duração customizada, segura a tecla pelo tempo especificado
                    if use_custom:
                        time.sleep(press_time)
                    
                    # Solta a tecla
                    if hasattr(key, 'char') and key.char:
                        self.keyboard_controller.release(key.char)
                    else:
                        self.keyboard_controller.release(key)
                except:
                    pass
                
                # Aguarda o intervalo entre teclas
                time.sleep(interval)
            
            executed += 1
        
        self.is_auto_keyboard = False
        self.root.after(0, self.update_keyboard_stopped)
    
    def update_keyboard_stopped(self):
        """Atualiza UI quando a sequência para"""
        self.btn_keyboard.configure(text="▶ Executar Sequência", state="normal")
        self.btn_stop_keyboard.configure(state="disabled")
        self.keyboard_status.configure(text="⏸ Status: Parado", text_color="#ef4444")
    
    def stop_all(self):
        """Para todas as ações (chamado ao pressionar F9)"""
        self.is_clicking = False
        self.is_auto_keyboard = False
        self.is_capturing_key = False
        
        self.root.after(0, self.update_click_stopped)
        self.root.after(0, self.update_keyboard_stopped)
        self.root.after(0, lambda: self.btn_capture_key.configure(text="🎯 Adicionar Tecla", state="normal"))
        self.root.after(0, lambda: self.capture_status.configure(text="✅ Pronto para adicionar teclas", text_color="#3b82f6"))
    
    def on_closing(self):
        """Fecha a aplicação"""
        self.is_clicking = False
        self.is_auto_keyboard = False
        self.listener.stop()
        self.root.destroy()


def main():
    root = ctk.CTk()
    app = AutoClickerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
