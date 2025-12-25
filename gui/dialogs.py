import customtkinter as ctk
from tkinter import messagebox
import os
import sys
import subprocess
import json


class Dialogs:
    """Gerencia todos os diálogos da aplicação"""
    
    def __init__(self, root, translations, app):
        self.root = root
        self.translations = translations
        self.app = app
    
    def show_preferences(self):
        """Abre janela de preferências"""
        prefs_window = ctk.CTkToplevel(self.root)
        prefs_window.title(self.translations["dialogs"]["preferences_title"])
        prefs_window.geometry("700x600")
        prefs_window.transient(self.root)
        
        # Centralizar
        prefs_window.update_idletasks()
        x = (prefs_window.winfo_screenwidth() // 2) - 350
        y = (prefs_window.winfo_screenheight() // 2) - 300
        prefs_window.geometry(f'700x600+{x}+{y}')
        
        # Header
        header = ctk.CTkLabel(
            prefs_window,
            text=self.translations["dialogs"]["preferences_title"],
            font=ctk.CTkFont(size=20, weight="bold")
        )
        header.pack(pady=20)
        
        # Notebook para diferentes configurações
        tabview = ctk.CTkTabview(prefs_window)
        tabview.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        # Tab de Menu
        tab_menu = tabview.add(self.translations["dialogs"]["menu_configuration_tab"])
        self._create_menu_config_tab(tab_menu)
        
        # Tab de Aparência (placeholder para futuro)
        tab_appearance = tabview.add(self.translations["dialogs"]["appearance_tab"])
        ctk.CTkLabel(
            tab_appearance,
            text=self.translations["dialogs"]["appearance_coming_soon"],
            font=ctk.CTkFont(size=12),
            text_color=("#787880", "#6a6a6a")
        ).pack(pady=40)
        
        # Botões de ação
        button_frame = ctk.CTkFrame(prefs_window, fg_color="transparent")
        button_frame.pack(pady=10)
        
        save_btn = ctk.CTkButton(
            button_frame,
            text=self.translations["dialogs"]["save_and_apply"],
            command=lambda: self._save_preferences(prefs_window),
            fg_color=("#16a34a", "#15803d"),
            hover_color=("#15803d", "#166534"),
            height=36,
            width=140
        )
        save_btn.pack(side="left", padx=5)
        
        close_btn = ctk.CTkButton(
            button_frame,
            text=self.translations["common"]["close"],
            command=prefs_window.destroy,
            fg_color=("#dc2626", "#b91c1c"),
            hover_color=("#b91c1c", "#991b1b"),
            height=36,
            width=120
        )
        close_btn.pack(side="left", padx=5)
        
        # Armazenar referência para salvar depois
        self.prefs_window = prefs_window
    
    def _create_menu_config_tab(self, parent):
        """Cria tab de configuração do menu"""
        # Carregar configuração atual
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "menu_config.json"
        )
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                self.menu_config_data = json.load(f)
        except:
            self.menu_config_data = {}
        
        # Scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Info
        info_label = ctk.CTkLabel(
            scroll_frame,
            text=self.translations["dialogs"]["enable_disable_items"],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w"
        )
        info_label.pack(fill="x", pady=(0, 15))
        
        self.menu_checkboxes = {}
        
        # Criar checkboxes para cada menu e item
        for menu_name, menu_data in self.menu_config_data.items():
            # Frame do menu
            menu_frame = ctk.CTkFrame(scroll_frame, fg_color=("#2b2b2b", "#1a1a1a"))
            menu_frame.pack(fill="x", pady=5)
            
            # Checkbox do menu principal
            menu_enabled = menu_data.get("enabled", True)
            menu_var = ctk.BooleanVar(value=menu_enabled)
            
            menu_cb = ctk.CTkCheckBox(
                menu_frame,
                text=f"📁 {menu_name}",
                variable=menu_var,
                font=ctk.CTkFont(size=14, weight="bold"),
                command=lambda mn=menu_name, mv=menu_var: self._toggle_menu_items(mn, mv.get())
            )
            menu_cb.pack(anchor="w", padx=10, pady=8)
            
            self.menu_checkboxes[menu_name] = {"enabled": menu_var, "items": {}}
            
            # Items do menu
            items = menu_data.get("items", [])
            for i, item in enumerate(items):
                if item.get("separator"):
                    continue
                
                item_label = item.get("label", "")
                item_enabled = item.get("enabled", True)
                item_var = ctk.BooleanVar(value=item_enabled)
                
                item_cb = ctk.CTkCheckBox(
                    menu_frame,
                    text=f"  └ {item_label}",
                    variable=item_var,
                    font=ctk.CTkFont(size=12),
                    text_color=("#b0b0b0", "#909090")
                )
                item_cb.pack(anchor="w", padx=30, pady=3)
                
                self.menu_checkboxes[menu_name]["items"][i] = item_var
    
    def _toggle_menu_items(self, menu_name, enabled):
        """Ativa/desativa todos os items de um menu"""
        if menu_name in self.menu_checkboxes:
            for item_var in self.menu_checkboxes[menu_name]["items"].values():
                item_var.set(enabled)
    
    def _save_preferences(self, window):
        """Salva as preferências editadas"""
        # Atualizar menu_config_data com os valores dos checkboxes
        for menu_name, menu_data in self.menu_checkboxes.items():
            if menu_name in self.menu_config_data:
                # Atualizar menu enabled
                self.menu_config_data[menu_name]["enabled"] = menu_data["enabled"].get()
                
                # Atualizar items enabled
                items = self.menu_config_data[menu_name].get("items", [])
                for item_idx, item_var in menu_data["items"].items():
                    if item_idx < len(items) and not items[item_idx].get("separator"):
                        items[item_idx]["enabled"] = item_var.get()
        
        # Salvar no arquivo
        config_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "config",
            "menu_config.json"
        )
        
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.menu_config_data, f, indent=2)
            
            # Atualizar configuração na aplicação
            self.app.menu_config = self.app.load_menu_config()
            self.app.menu_bar.create(self.app.menu_config)
            
            messagebox.showinfo(
                self.translations["dialog_titles"]["success"],
                self.translations["dialogs"]["prefs_saved"]
            )
            window.destroy()
        except Exception as e:
            messagebox.showerror(
                self.translations["dialog_titles"]["error"],
                self.translations["dialogs"]["prefs_save_error"].format(error=e)
            )
    
    def show_keyboard_shortcuts(self):
        """Mostra atalhos do teclado"""
        shortcuts_window = ctk.CTkToplevel(self.root)
        shortcuts_window.title(self.translations["dialogs"]["shortcuts_title"])
        shortcuts_window.geometry("450x350")
        shortcuts_window.transient(self.root)
        shortcuts_window.grab_set()
        
        # Centralizar
        shortcuts_window.update_idletasks()
        x = (shortcuts_window.winfo_screenwidth() // 2) - 225
        y = (shortcuts_window.winfo_screenheight() // 2) - 175
        shortcuts_window.geometry(f'450x350+{x}+{y}')
        
        shortcuts_window.lift()
        shortcuts_window.focus()
        
        header = ctk.CTkLabel(
            shortcuts_window,
            text=self.translations["dialogs"]["shortcuts_title"],
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header.pack(pady=20)
        
        shortcuts = [
            ("F9", self.translations["shortcuts"]["shortcuts"][0]["action"]),
            ("Ctrl+S", self.translations["shortcuts"]["shortcuts"][1]["action"]),
            ("Ctrl+O", self.translations["shortcuts"]["shortcuts"][2]["action"]),
            ("F11", self.translations["shortcuts"]["shortcuts"][3]["action"]),
            ("Esc", self.translations["shortcuts"]["shortcuts"][4]["action"])
        ]
        
        for key, desc in shortcuts:
            row = ctk.CTkFrame(shortcuts_window, fg_color="transparent")
            row.pack(fill="x", padx=30, pady=5)
            
            key_label = ctk.CTkLabel(
                row,
                text=key,
                font=ctk.CTkFont(size=13, weight="bold"),
                width=100,
                anchor="w"
            )
            key_label.pack(side="left")
            
            desc_label = ctk.CTkLabel(
                row,
                text=desc,
                font=ctk.CTkFont(size=12),
                text_color=("#787880", "#6a6a6a"),
                anchor="w"
            )
            desc_label.pack(side="left", padx=20)
        
        close_btn = ctk.CTkButton(
            shortcuts_window,
            text=self.translations["common"]["close"],
            command=shortcuts_window.destroy,
            height=36,
            width=120
        )
        close_btn.pack(pady=20)
    
    def show_about(self):
        """Mostra diálogo sobre o aplicativo"""
        about_window = ctk.CTkToplevel(self.root)
        about_window.title(self.translations["dialogs"]["about_title"])
        about_window.geometry("400x300")
        about_window.transient(self.root)
        about_window.grab_set()
        
        # Centralizar
        about_window.update_idletasks()
        x = (about_window.winfo_screenwidth() // 2) - 200
        y = (about_window.winfo_screenheight() // 2) - 150
        about_window.geometry(f'400x300+{x}+{y}')
        
        about_window.lift()
        about_window.focus()
        
        title = ctk.CTkLabel(
            about_window,
            text=self.translations["app_title"],
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(pady=30)
        
        version = ctk.CTkLabel(
            about_window,
            text=self.translations["dialogs"]["about_version"],
            font=ctk.CTkFont(size=14)
        )
        version.pack(pady=5)
        
        desc = ctk.CTkLabel(
            about_window,
            text=self.translations["dialogs"]["about_description"],
            font=ctk.CTkFont(size=12),
            text_color=("#787880", "#6a6a6a")
        )
        desc.pack(pady=20)
        
        close_btn = ctk.CTkButton(
            about_window,
            text=self.translations["common"]["close"],
            command=about_window.destroy,
            height=36,
            width=120
        )
        close_btn.pack(pady=20)
    
    def show_language_selector(self):
        """Mostra seletor de idioma"""
        lang_window = ctk.CTkToplevel(self.root)
        lang_window.title(self.translations["dialogs"]["language_title"])
        lang_window.geometry("400x250")
        lang_window.transient(self.root)
        lang_window.grab_set()
        
        # Centralizar
        lang_window.update_idletasks()
        x = (lang_window.winfo_screenwidth() // 2) - 200
        y = (lang_window.winfo_screenheight() // 2) - 125
        lang_window.geometry(f'400x250+{x}+{y}')
        
        header = ctk.CTkLabel(
            lang_window,
            text=self.translations["dialogs"]["language_title"],
            font=ctk.CTkFont(size=18, weight="bold")
        )
        header.pack(pady=20)
        
        desc = ctk.CTkLabel(
            lang_window,
            text=self.translations["dialogs"]["language_description"],
            font=ctk.CTkFont(size=12),
            text_color=("#787880", "#6a6a6a")
        )
        desc.pack(pady=10)
        
        # Botões de idioma
        btn_en = ctk.CTkButton(
            lang_window,
            text=self.translations["dialogs"]["language_english"],
            command=lambda: self.set_language("en-US", lang_window),
            width=250,
            height=40,
            corner_radius=6,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        btn_en.pack(pady=5)
        
        btn_pt = ctk.CTkButton(
            lang_window,
            text=self.translations["dialogs"]["language_portuguese"],
            command=lambda: self.set_language("pt-BR", lang_window),
            width=250,
            height=40,
            corner_radius=6,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        btn_pt.pack(pady=5)
    
    def set_language(self, language, window):
        """Define o idioma e reinicia o app"""
        window.destroy()
        
        # Perguntar confirmação
        lang_names = {
            "en-US": self.translations["dialogs"]["language_english"], 
            "pt-BR": self.translations["dialogs"]["language_portuguese"]
        }
        msg = self.translations["messages"].get("language_restart_confirm", 
            f"The application will restart to apply the new language ({lang_names.get(language, language)}).\n\nAll running automations will be stopped.\n\nContinue?")
        
        result = messagebox.askyesno(
            self.translations["dialogs"]["language_title"],
            msg
        )
        
        if result:
            # Parar todas as automações
            self.app.stop_all()
            
            # Salvar estado atual
            self.app.save_current_state()
            
            # Salvar nova configuração de idioma
            self.app.save_language_config(language)
            
            # Restart do aplicativo
            script = os.path.join(os.path.dirname(os.path.dirname(__file__)), "main.py")
            
            # Fechar a aplicação atual
            self.root.after(100, self.root.destroy)
            
            # Reiniciar em novo processo
            if getattr(sys, 'frozen', False):
                subprocess.Popen([sys.executable])
            else:
                subprocess.Popen([sys.executable, script])
