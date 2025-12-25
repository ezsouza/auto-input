import customtkinter as ctk
from tkinter import messagebox
from core.auto_keyboard import AutoKeyboard


class KeyboardTab:
    """Gerencia a aba de Auto Keyboard"""
    
    def __init__(self, parent, translations, auto_keyboard, window_manager):
        self.parent = parent
        self.translations = translations
        self.auto_keyboard = auto_keyboard
        self.window_manager = window_manager
        self.selected_window = None
        self.is_capturing_key = False
        
        # Widgets que serão criados
        self.window_selector_label = None
        self.btn_capture_key = None
        self.btn_clear_keys = None
        self.capture_status = None
        self.keys_textbox = None
        self.keyboard_interval = None
        self.keyboard_interval_label = None
        self.use_custom_press = None
        self.custom_press_checkbox = None
        self.press_duration = None
        self.press_duration_label = None
        self.keyboard_count = None
        self.btn_keyboard = None
        self.btn_stop_keyboard = None
        self.keyboard_status = None
    
    def create(self):
        """Cria o conteúdo da aba"""
        keyboard_frame = ctk.CTkScrollableFrame(self.parent, fg_color="transparent")
        keyboard_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Seção: Target Window
        self._create_target_window_section(keyboard_frame)
        
        # Seção: Keys Sequence
        self._create_keys_sequence_section(keyboard_frame)
        
        # Seção: Settings
        self._create_settings_section(keyboard_frame)
        
        # Seção: Controls
        self._create_controls_section(keyboard_frame)
        
        return keyboard_frame
    
    def _create_target_window_section(self, parent):
        """Cria a seção de seleção de janela"""
        target_card = ctk.CTkFrame(parent, corner_radius=8)
        target_card.pack(fill="x", pady=(0, 15))
        
        card_header = ctk.CTkFrame(target_card, fg_color="transparent")
        card_header.pack(fill="x", padx=20, pady=(15, 10))
        
        ctk.CTkLabel(
            card_header,
            text=self.translations["target_window"]["title"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(side="left")
        
        card_content = ctk.CTkFrame(target_card, fg_color="transparent")
        card_content.pack(fill="x", padx=20, pady=(0, 15))
        
        window_display = ctk.CTkFrame(card_content, fg_color=("#2b2b2b", "#1a1a1a"), corner_radius=6, height=50)
        window_display.pack(fill="x", pady=(0, 10))
        window_display.pack_propagate(False)
        
        self.window_selector_label = ctk.CTkLabel(
            window_display,
            text=self.translations["target_window"]["any_window"],
            font=ctk.CTkFont(size=13),
            text_color=("#787880", "#6a6a6a"),
            anchor="w"
        )
        self.window_selector_label.pack(side="left", padx=15, pady=15)
        
        ctk.CTkButton(
            card_content,
            text=self.translations["target_window"]["select_button"],
            command=self.open_window_selector,
            width=160,
            height=36,
            corner_radius=6,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w")
    
    def _create_keys_sequence_section(self, parent):
        """Cria a seção de sequência de teclas"""
        keys_card = ctk.CTkFrame(parent, corner_radius=8)
        keys_card.pack(fill="x", pady=(0, 15))
        
        keys_header = ctk.CTkFrame(keys_card, fg_color="transparent")
        keys_header.pack(fill="x", padx=20, pady=(15, 10))
        
        ctk.CTkLabel(
            keys_header,
            text=self.translations["keyboard_settings"]["keys_sequence"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(side="left")
        
        keys_content = ctk.CTkFrame(keys_card, fg_color="transparent")
        keys_content.pack(fill="both", padx=20, pady=(0, 15))
        
        # Botões de ação
        action_row = ctk.CTkFrame(keys_content, fg_color="transparent")
        action_row.pack(fill="x", pady=(0, 10))
        
        self.btn_capture_key = ctk.CTkButton(
            action_row,
            text=self.translations["keyboard_settings"]["add_key"],
            command=self.start_key_capture,
            width=140,
            height=36,
            corner_radius=6,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_capture_key.pack(side="left", padx=(0, 10))
        
        self.btn_clear_keys = ctk.CTkButton(
            action_row,
            text=self.translations["keyboard_settings"]["clear_all"],
            command=self.clear_keys,
            width=120,
            height=36,
            corner_radius=6,
            fg_color=("#dc2626", "#b91c1c"),
            hover_color=("#b91c1c", "#991b1b"),
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_clear_keys.pack(side="left")
        
        # Status de captura
        self.capture_status = ctk.CTkLabel(
            keys_content,
            text=self.translations["keyboard_settings"]["ready_capture"],
            font=ctk.CTkFont(size=12),
            text_color=("#787880", "#6a6a6a")
        )
        self.capture_status.pack(anchor="w", pady=(0, 10))
        
        # Lista de teclas
        self.keys_textbox = ctk.CTkTextbox(
            keys_content,
            height=90,
            corner_radius=6,
            font=ctk.CTkFont(size=12)
        )
        self.keys_textbox.pack(fill="x")
        self.keys_textbox.configure(state="disabled")
    
    def _create_settings_section(self, parent):
        """Cria a seção de configurações"""
        settings_card = ctk.CTkFrame(parent, corner_radius=8)
        settings_card.pack(fill="x", pady=(0, 15))
        
        settings_header = ctk.CTkFrame(settings_card, fg_color="transparent")
        settings_header.pack(fill="x", padx=20, pady=(15, 10))
        
        ctk.CTkLabel(
            settings_header,
            text=self.translations["keyboard_settings"]["title"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w")
        
        settings_content = ctk.CTkFrame(settings_card, fg_color="transparent")
        settings_content.pack(fill="both", padx=20, pady=(0, 15))
        
        # Intervalo
        interval_row = ctk.CTkFrame(settings_content, fg_color="transparent")
        interval_row.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            interval_row,
            text=self.translations["keyboard_settings"]["interval"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            anchor="w"
        ).pack(side="left", padx=(0, 10))
        
        self.keyboard_interval = ctk.CTkSlider(
            interval_row,
            from_=0.01,
            to=5.0,
            width=300,
            command=self.update_keyboard_interval_label
        )
        self.keyboard_interval.set(0.1)
        self.keyboard_interval.pack(side="left", padx=10)
        
        self.keyboard_interval_label = ctk.CTkLabel(
            interval_row,
            text="0.10s",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=60,
            anchor="e"
        )
        self.keyboard_interval_label.pack(side="left")
        
        # Hold duration
        self.use_custom_press = ctk.BooleanVar(value=False)
        hold_row = ctk.CTkFrame(settings_content, fg_color="transparent")
        hold_row.pack(fill="x", pady=5)
        
        self.custom_press_checkbox = ctk.CTkCheckBox(
            hold_row,
            text=self.translations["keyboard_settings"]["hold_duration"],
            variable=self.use_custom_press,
            command=self.toggle_custom_press,
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100
        )
        self.custom_press_checkbox.pack(side="left", padx=(0, 10))
        
        self.press_duration = ctk.CTkSlider(
            hold_row,
            from_=0.1,
            to=10.0,
            width=300,
            command=self.update_press_duration_label,
            state="disabled"
        )
        self.press_duration.set(1.0)
        self.press_duration.pack(side="left", padx=10)
        
        self.press_duration_label = ctk.CTkLabel(
            hold_row,
            text="1.00s",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=60,
            anchor="e",
            text_color=("#787880", "#6a6a6a")
        )
        self.press_duration_label.pack(side="left")
        
        # Repetições
        repeat_row = ctk.CTkFrame(settings_content, fg_color="transparent")
        repeat_row.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            repeat_row,
            text=self.translations["keyboard_settings"]["repeat"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            anchor="w"
        ).pack(side="left", padx=(0, 10))
        
        self.keyboard_count = ctk.CTkEntry(
            repeat_row,
            width=120,
            placeholder_text=self.translations["keyboard_settings"]["repeat_placeholder"]
        )
        self.keyboard_count.insert(0, "0")
        self.keyboard_count.pack(side="left")
    
    def _create_controls_section(self, parent):
        """Cria a seção de controles"""
        controls_card = ctk.CTkFrame(parent, corner_radius=8)
        controls_card.pack(fill="x", pady=(0, 10))
        
        controls_content = ctk.CTkFrame(controls_card, fg_color="transparent")
        controls_content.pack(fill="x", padx=20, pady=15)
        
        btn_row = ctk.CTkFrame(controls_content, fg_color="transparent")
        btn_row.pack(fill="x")
        
        self.btn_keyboard = ctk.CTkButton(
            btn_row,
            text=self.translations["controls"]["start"],
            command=self.toggle_auto_keyboard,
            width=200,
            height=44,
            corner_radius=6,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_keyboard.pack(side="left", padx=(0, 10))
        
        self.btn_stop_keyboard = ctk.CTkButton(
            btn_row,
            text=self.translations["controls"]["stop"],
            command=self.stop_auto_keyboard,
            width=120,
            height=44,
            corner_radius=6,
            fg_color=("#dc2626", "#b91c1c"),
            hover_color=("#b91c1c", "#991b1b"),
            font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled"
        )
        self.btn_stop_keyboard.pack(side="left")
        
        self.keyboard_status = ctk.CTkLabel(
            btn_row,
            text=self.translations["status"]["idle"],
            font=ctk.CTkFont(size=13),
            text_color=("#787880", "#6a6a6a")
        )
        self.keyboard_status.pack(side="left", padx=20)
    
    def open_window_selector(self):
        """Abre o seletor de janelas"""
        from .window_selector import WindowSelector
        selector = WindowSelector(self.parent, self.window_manager)
        self.parent.wait_window(selector)
        
        if hasattr(selector, 'selected_window'):
            if selector.selected_window is None:
                display_text = self.translations["target_window"]["any_window"]
            else:
                display_text = selector.selected_window.title[:40] + "..." if len(selector.selected_window.title) > 40 else selector.selected_window.title
            
            self.window_selector_label.configure(text=display_text)
            self.selected_window = selector.selected_window
    
    def start_key_capture(self):
        """Inicia o modo de captura de tecla"""
        self.is_capturing_key = True
        self.btn_capture_key.configure(text=self.translations["keyboard_settings"]["press_key"], state="disabled")
        self.capture_status.configure(
            text=self.translations["keyboard_settings"]["waiting_key"],
            text_color=("#fbbf24", "#f59e0b")
        )
    
    def capture_key(self, key):
        """Captura a tecla pressionada"""
        self.is_capturing_key = False
        
        keys_list = self.auto_keyboard.keys_sequence.copy()
        keys_list.append(key)
        self.auto_keyboard.set_keys_sequence(keys_list)
        
        key_name = AutoKeyboard.get_key_name(key)
        self._add_key_to_list(key_name)
    
    def _add_key_to_list(self, key_name):
        """Adiciona a tecla capturada à lista"""
        self.keys_textbox.configure(state="normal")
        current_text = self.keys_textbox.get("1.0", "end-1c")
        if current_text:
            self.keys_textbox.insert("end", f", {key_name}")
        else:
            self.keys_textbox.insert("end", key_name)
        self.keys_textbox.configure(state="disabled")
        
        self.btn_capture_key.configure(text=self.translations["keyboard_settings"]["add_key"], state="normal")
        total_keys = len(self.auto_keyboard.keys_sequence)
        self.capture_status.configure(
            text=self.translations["keyboard_settings"]["key_added"].format(key=key_name, total=total_keys),
            text_color=("#4ade80", "#22c55e")
        )
        
        # Reset status após 2 segundos
        if hasattr(self.parent, 'after'):
            self.parent.after(2000, lambda: self.capture_status.configure(
                text=self.translations["keyboard_settings"]["ready_capture"],
                text_color=("#787880", "#6a6a6a")
            ))
    
    def clear_keys(self):
        """Limpa todas as teclas"""
        self.auto_keyboard.set_keys_sequence([])
        self.keys_textbox.configure(state="normal")
        self.keys_textbox.delete("1.0", "end")
        self.keys_textbox.configure(state="disabled")
        self.capture_status.configure(
            text=self.translations["keyboard_settings"]["sequence_cleared"],
            text_color=("#4ade80", "#22c55e")
        )
        
        if hasattr(self.parent, 'after'):
            self.parent.after(2000, lambda: self.capture_status.configure(
                text=self.translations["keyboard_settings"]["ready_capture"],
                text_color=("#787880", "#6a6a6a")
            ))
    
    def update_keyboard_interval_label(self, value):
        """Atualiza o label do intervalo"""
        self.keyboard_interval_label.configure(text=f"{float(value):.2f}s")
    
    def update_press_duration_label(self, value):
        """Atualiza o label da duração de pressão"""
        self.press_duration_label.configure(text=f"{float(value):.2f}s")
    
    def toggle_custom_press(self):
        """Habilita/desabilita a duração customizada"""
        if self.use_custom_press.get():
            self.press_duration.configure(state="normal")
            self.press_duration_label.configure(text_color=("#e8e8e8", "#d0d0d0"))
        else:
            self.press_duration.configure(state="disabled")
            self.press_duration_label.configure(text_color=("#787880", "#6a6a6a"))
    
    def toggle_auto_keyboard(self):
        """Inicia a execução da sequência"""
        if not self.auto_keyboard.is_running:
            if not self.auto_keyboard.keys_sequence:
                messagebox.showwarning(
                    self.translations["messages"].get("warning", "Warning"),
                    self.translations["messages"]["no_keys"]
                )
                return
            
            interval = self.keyboard_interval.get()
            count = int(self.keyboard_count.get() or "0")
            use_custom = self.use_custom_press.get()
            press_time = self.press_duration.get()
            
            success = self.auto_keyboard.start(interval, count, use_custom, press_time, self.selected_window)
            
            if success:
                self.btn_keyboard.configure(text=self.translations["controls"]["pause"], state="disabled")
                self.btn_stop_keyboard.configure(state="normal")
                total_keys = len(self.auto_keyboard.keys_sequence)
                self.keyboard_status.configure(
                    text=f"{self.translations['status']['running']} ({total_keys} keys)",
                    text_color=("#4ade80", "#22c55e")
                )
                # Notificar o parent sobre mudança de status
                if hasattr(self.parent, 'master') and hasattr(self.parent.master, 'update_global_status'):
                    self.parent.master.update_global_status(self.translations["status"]["running"], ("#fbbf24", "#f59e0b"))
    
    def stop_auto_keyboard(self):
        """Para o auto keyboard"""
        self.auto_keyboard.stop()
        self.update_stopped()
    
    def update_stopped(self):
        """Atualiza UI quando para"""
        self.btn_keyboard.configure(text=self.translations["controls"]["start"], state="normal")
        self.btn_stop_keyboard.configure(state="disabled")
        self.keyboard_status.configure(
            text=self.translations["status"]["idle"],
            text_color=("#787880", "#6a6a6a")
        )
    
    def clear_settings(self):
        """Limpa todas as configurações"""
        self.keyboard_interval.set(0.1)
        self.use_custom_press.set(False)
        self.press_duration.set(1.0)
        self.keyboard_count.delete(0, "end")
        self.keyboard_count.insert(0, "0")
        self.update_keyboard_interval_label(0.1)
        self.toggle_custom_press()
        self.clear_keys()
        self.selected_window = None
        self.window_selector_label.configure(text=self.translations["target_window"]["any_window"])
    
    def get_config(self):
        """Retorna a configuração atual"""
        return {
            "interval": self.keyboard_interval.get(),
            "use_custom_press": self.use_custom_press.get(),
            "press_duration": self.press_duration.get(),
            "repeat": self.keyboard_count.get(),
            "keys": [AutoKeyboard.get_key_name(k) for k in self.auto_keyboard.keys_sequence]
        }
    
    def set_config(self, config):
        """Aplica uma configuração"""
        self.keyboard_interval.set(config.get("interval", 0.1))
        self.use_custom_press.set(config.get("use_custom_press", False))
        self.press_duration.set(config.get("press_duration", 1.0))
        self.keyboard_count.delete(0, "end")
        self.keyboard_count.insert(0, config.get("repeat", "0"))
        self.update_keyboard_interval_label(self.keyboard_interval.get())
        self.toggle_custom_press()
