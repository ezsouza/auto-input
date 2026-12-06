import customtkinter as ctk
from tkinter import messagebox
from threading import TIMEOUT_MAX


class MouseTab:
    """Gerencia a aba de Auto Click"""
    
    def __init__(self, parent, translations, auto_clicker, window_manager):
        self.parent = parent
        self.translations = translations
        self.auto_clicker = auto_clicker
        self.window_manager = window_manager
        self.selected_window = None
        
        # Widgets que serão criados
        self.window_selector_label = None
        self.click_interval = None
        self.interval_label = None
        self.mouse_button = None
        self.click_type = None
        self.click_count = None
        self.btn_click = None
        self.btn_stop_click = None
        self.click_status = None
    
    def create(self):
        """Cria o conteúdo da aba"""
        # Scrollable container
        mouse_frame = ctk.CTkScrollableFrame(self.parent, fg_color="transparent")
        mouse_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Seção: Target Window
        self._create_target_window_section(mouse_frame)
        
        # Seção: Settings
        self._create_settings_section(mouse_frame)
        
        # Seção: Controls
        self._create_controls_section(mouse_frame)
        
        return mouse_frame
    
    def _create_target_window_section(self, parent):
        """Cria a seção de seleção de janela"""
        target_card = ctk.CTkFrame(parent, corner_radius=8)
        target_card.pack(fill="x", pady=(0, 15))
        
        # Header
        card_header = ctk.CTkFrame(target_card, fg_color="transparent")
        card_header.pack(fill="x", padx=20, pady=(15, 10))
        
        ctk.CTkLabel(
            card_header,
            text=self.translations["target_window"]["title"],
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w"
        ).pack(side="left")
        
        # Content
        card_content = ctk.CTkFrame(target_card, fg_color="transparent")
        card_content.pack(fill="x", padx=20, pady=(0, 15))
        
        # Display da janela selecionada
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
        
        # Botão de seleção
        ctk.CTkButton(
            card_content,
            text=self.translations["target_window"]["select_button"],
            command=self.open_window_selector,
            width=160,
            height=36,
            corner_radius=6,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w")
    
    def _create_settings_section(self, parent):
        """Cria a seção de configurações de clique"""
        settings_card = ctk.CTkFrame(parent, corner_radius=8)
        settings_card.pack(fill="x", pady=(0, 15))
        
        settings_header = ctk.CTkFrame(settings_card, fg_color="transparent")
        settings_header.pack(fill="x", padx=20, pady=(15, 10))
        
        ctk.CTkLabel(
            settings_header,
            text=self.translations["click_settings"]["title"],
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w")
        
        settings_content = ctk.CTkFrame(settings_card, fg_color="transparent")
        settings_content.pack(fill="both", padx=20, pady=(0, 15))
        
        # Row 1: Intervalo
        interval_row = ctk.CTkFrame(settings_content, fg_color="transparent")
        interval_row.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            interval_row,
            text=self.translations["click_settings"]["interval"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            anchor="w"
        ).pack(side="left", padx=(0, 10))
        
        self.click_interval = ctk.CTkSlider(interval_row, from_=0.01, to=5.0, width=300, command=self.update_interval_label)
        self.click_interval.set(1.0)
        self.click_interval.pack(side="left", padx=10)
        
        self.interval_label = ctk.CTkLabel(
            interval_row,
            text="1.00s",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=60,
            anchor="e"
        )
        self.interval_label.pack(side="left")
        
        # Row 2: Mouse Button e Click Type
        row2 = ctk.CTkFrame(settings_content, fg_color="transparent")
        row2.pack(fill="x", pady=5)
        
        btn_col = ctk.CTkFrame(row2, fg_color="transparent")
        btn_col.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkLabel(
            btn_col,
            text=self.translations["click_settings"]["button"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        ).pack(anchor="w", pady=(0, 5))
        
        self.mouse_button = ctk.CTkComboBox(
            btn_col,
            values=[
                self.translations["click_settings"]["button_left"],
                self.translations["click_settings"]["button_right"],
                self.translations["click_settings"]["button_middle"]
            ],
            width=180,
            state="readonly"
        )
        self.mouse_button.set(self.translations["click_settings"]["button_left"])
        self.mouse_button.pack(fill="x")
        
        type_col = ctk.CTkFrame(row2, fg_color="transparent")
        type_col.pack(side="left", fill="x", expand=True)
        
        ctk.CTkLabel(
            type_col,
            text=self.translations["click_settings"]["type"],
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        ).pack(anchor="w", pady=(0, 5))
        
        self.click_type = ctk.CTkComboBox(
            type_col,
            values=[
                self.translations["click_settings"]["type_single"],
                self.translations["click_settings"]["type_double"]
            ],
            width=180,
            state="readonly"
        )
        self.click_type.set(self.translations["click_settings"]["type_single"])
        self.click_type.pack(fill="x")
        
        # Row 3: Repetições
        repeat_row = ctk.CTkFrame(settings_content, fg_color="transparent")
        repeat_row.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            repeat_row,
            text=self.translations["click_settings"]["repeat"],
            font=ctk.CTkFont(size=12, weight="bold"),
            width=100,
            anchor="w"
        ).pack(side="left", padx=(0, 10))
        
        self.click_count = ctk.CTkEntry(
            repeat_row,
            width=120,
            placeholder_text=self.translations["click_settings"]["repeat_placeholder"]
        )
        self.click_count.insert(0, "0")
        self.click_count.pack(side="left")

        self.repeat_batches = ctk.CTkCheckBox(
            settings_content, text=self.translations["click_settings"]["repeat_batches"],
            command=self._update_batch_controls
        )
        self.repeat_batches.pack(anchor="w", pady=5)

        pause_row = ctk.CTkFrame(settings_content, fg_color="transparent")
        pause_row.pack(fill="x", pady=5)
        ctk.CTkLabel(
            pause_row, text=self.translations["click_settings"]["batch_pause"],
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=(0, 10))
        self.batch_pause = ctk.CTkEntry(pause_row, width=120)
        self.batch_pause.insert(0, "10")
        self.batch_pause.pack(side="left")
        self._update_batch_controls()

    def _update_batch_controls(self):
        self.batch_pause.configure(state="normal" if self.repeat_batches.get() else "disabled")
    
    def _create_controls_section(self, parent):
        """Cria a seção de controles"""
        controls_card = ctk.CTkFrame(parent, corner_radius=8)
        controls_card.pack(fill="x", pady=(0, 10))
        
        controls_content = ctk.CTkFrame(controls_card, fg_color="transparent")
        controls_content.pack(fill="x", padx=20, pady=15)
        
        btn_row = ctk.CTkFrame(controls_content, fg_color="transparent")
        btn_row.pack(fill="x")
        
        self.btn_click = ctk.CTkButton(
            btn_row,
            text=self.translations["controls"]["start"],
            command=self.toggle_clicking,
            width=200,
            height=44,
            corner_radius=6,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_click.pack(side="left", padx=(0, 10))
        
        self.btn_stop_click = ctk.CTkButton(
            btn_row,
            text=self.translations["controls"]["stop"],
            command=self.stop_clicking,
            width=120,
            height=44,
            corner_radius=6,
            fg_color=("#dc2626", "#b91c1c"),
            hover_color=("#b91c1c", "#991b1b"),
            font=ctk.CTkFont(size=14, weight="bold"),
            state="disabled"
        )
        self.btn_stop_click.pack(side="left")
        
        self.click_status = ctk.CTkLabel(
            btn_row,
            text=self.translations["status"]["idle"],
            font=ctk.CTkFont(size=13),
            text_color=("#787880", "#6a6a6a")
        )
        self.click_status.pack(side="left", padx=20)
    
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
    
    def update_interval_label(self, value):
        """Atualiza o label do intervalo"""
        self.interval_label.configure(text=f"{float(value):.2f}s")
    
    def toggle_clicking(self):
        """Inicia ou para o auto clicker"""
        if not self.auto_clicker.is_clicking:
            interval = self.click_interval.get()
            button = self._get_button_key(self.mouse_button.get())
            click_type = self._get_type_key(self.click_type.get())
            repeating = self.repeat_batches.get()
            try:
                count = int(self.click_count.get() or "0")
                if count < 0 or (repeating and count == 0):
                    raise ValueError
            except ValueError:
                key = "invalid_batch_count" if repeating else "invalid_count"
                messagebox.showerror(self.translations["dialog_titles"]["error"],
                                     self.translations["click_settings"][key], parent=self.parent)
                return
            pause = None
            if repeating:
                try:
                    pause = float(self.batch_pause.get().replace(",", "."))
                    if not 0 < pause <= TIMEOUT_MAX:
                        raise ValueError
                except ValueError:
                    messagebox.showerror(self.translations["dialog_titles"]["error"],
                                         self.translations["click_settings"]["invalid_pause"], parent=self.parent)
                    return

            success = self.auto_clicker.start(interval, button, click_type, count,
                                              self.selected_window, batch_pause=pause)
            
            if success:
                self.btn_click.configure(text=self.translations["controls"]["pause"], state="disabled")
                self.btn_stop_click.configure(state="normal")
                self.click_status.configure(
                    text=self.translations["status"]["running"],
                    text_color=("#4ade80", "#22c55e")
                )
                # Notificar o parent sobre mudança de status
                if hasattr(self.parent, 'master') and hasattr(self.parent.master, 'update_global_status'):
                    self.parent.master.update_global_status(self.translations["status"]["running"], ("#fbbf24", "#f59e0b"))
    
    def stop_clicking(self):
        """Para o auto clicker"""
        self.auto_clicker.stop()
        self.update_stopped()
    
    def update_stopped(self):
        """Atualiza UI quando clicker para"""
        self.btn_click.configure(text=self.translations["controls"]["start"], state="normal")
        self.btn_stop_click.configure(state="disabled")
        self.click_status.configure(
            text=self.translations["status"]["idle"],
            text_color=("#787880", "#6a6a6a")
        )
    
    def clear_settings(self):
        """Limpa todas as configurações"""
        self.set_config({})
        self.selected_window = None
        self.window_selector_label.configure(text=self.translations["target_window"]["any_window"])
    
    def _get_button_key(self, translated_value):
        """Retorna a chave independente do idioma para o botão"""
        button_map = {
            self.translations["click_settings"]["button_left"]: "left",
            self.translations["click_settings"]["button_right"]: "right",
            self.translations["click_settings"]["button_middle"]: "middle"
        }
        return button_map.get(translated_value, "left")
    
    def _get_button_translation(self, key):
        """Retorna a tradução do botão a partir da chave"""
        translations_map = {
            "left": self.translations["click_settings"]["button_left"],
            "right": self.translations["click_settings"]["button_right"],
            "middle": self.translations["click_settings"]["button_middle"]
        }
        return translations_map.get(key, self.translations["click_settings"]["button_left"])
    
    def _get_type_key(self, translated_value):
        """Retorna a chave independente do idioma para o tipo"""
        type_map = {
            self.translations["click_settings"]["type_single"]: "single",
            self.translations["click_settings"]["type_double"]: "double"
        }
        return type_map.get(translated_value, "single")
    
    def _get_type_translation(self, key):
        """Retorna a tradução do tipo a partir da chave"""
        translations_map = {
            "single": self.translations["click_settings"]["type_single"],
            "double": self.translations["click_settings"]["type_double"]
        }
        return translations_map.get(key, self.translations["click_settings"]["type_single"])
    
    def get_config(self):
        """Retorna a configuração atual (valores independentes de idioma)"""
        return {
            "interval": self.click_interval.get(),
            "button": self._get_button_key(self.mouse_button.get()),
            "click_type": self._get_type_key(self.click_type.get()),
            "repeat": self.click_count.get(),
            "repeat_batches": bool(self.repeat_batches.get()),
            "batch_pause": self.batch_pause.get()
        }
    
    def set_config(self, config):
        """Aplica uma configuração (recebe valores independentes de idioma)"""
        self.click_interval.set(config.get("interval", 1.0))
        
        # Traduzir button key para o idioma atual
        button_key = config.get("button", "left")
        self.mouse_button.set(self._get_button_translation(button_key))
        
        # Traduzir type key para o idioma atual
        type_key = config.get("click_type", "single")
        self.click_type.set(self._get_type_translation(type_key))
        
        self.click_count.delete(0, "end")
        self.click_count.insert(0, config.get("repeat", "0"))
        if config.get("repeat_batches") is True:
            self.repeat_batches.select()
        else:
            self.repeat_batches.deselect()
        self.batch_pause.configure(state="normal")
        self.batch_pause.delete(0, "end")
        self.batch_pause.insert(0, config.get("batch_pause", "10"))
        self._update_batch_controls()
        self.update_interval_label(self.click_interval.get())
