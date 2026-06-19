import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import json
from pynput.keyboard import Key, Listener as KeyboardListener
from core.window_manager import WindowManager
from core.auto_clicker import AutoClicker
from core.auto_keyboard import AutoKeyboard
from .mouse_tab import MouseTab
from .keyboard_tab import KeyboardTab
from .menu_bar import MenuBar
from .dialogs import Dialogs
from .documentation_window import DocumentationWindow
from core import updater
from version import UPDATE_CHECK_ENABLED


class AutoClickerApp:
    """Aplicação principal do AutoInput Pro"""
    
    def __init__(self, root):
        self.root = root
        
        # Carregar traduções
        self.load_translations()
        
        # Configurar janela
        self.setup_window()
        
        # Inicializar componentes do backend
        self.window_manager = WindowManager()
        self.auto_clicker = AutoClicker(self.window_manager)
        self.auto_keyboard = AutoKeyboard(self.window_manager)
        
        # Estados
        self.stop_key = Key.f9
        self.current_theme = "dark"
        
        # Configurações do menu
        self.menu_config = self.load_menu_config()
        
        # Inicializar módulos da UI
        self.mouse_tab = None
        self.keyboard_tab = None
        self.menu_bar = None
        self.dialogs = None
        
        # Listener de teclado
        self.listener = KeyboardListener(on_press=self.on_key_press)
        self.listener.start()
        
        # Widgets principais
        self.tabview = None
        self.global_status_indicator = None
        self.global_status_text = None
        
        # Criar interface
        self.create_widgets()
        
        # Carregar último estado
        self.root.after(100, self.load_last_state)

        # Verificar atualizações ao iniciar (em background, sem travar a UI)
        if UPDATE_CHECK_ENABLED:
            self.root.after(2500, self.check_for_updates)

    def check_for_updates(self):
        """Checa por novas versões no GitHub e avisa o usuário, se houver."""
        updater.check_async(self.root, language=self.current_language)

    def _icon_path(self):
        """Caminho do app.ico (funciona em dev e no .exe empacotado)."""
        base = os.path.dirname(os.path.dirname(__file__))  # raiz (dev) ou _internal (frozen)
        for candidate in (
            os.path.join(base, "assets", "app.ico"),            # empacotado
            os.path.join(base, "packaging", "assets", "app.ico"),  # dev
        ):
            if os.path.exists(candidate):
                return candidate
        return None

    def apply_window_icon(self):
        """Define o ícone da janela (favicon no canto superior esquerdo)."""
        icon = self._icon_path()
        if not icon:
            return
        try:
            self.root.iconbitmap(icon)
        except Exception:
            pass

    def setup_window(self):
        """Configura a janela principal"""
        self.root.title(self.translations["app_title"])
        self.root.geometry("900x720")

        # Ícone da janela (CustomTkinter redefine o ícone ~200ms após criar;
        # aplicamos agora e reaplicamos depois para garantir)
        self.apply_window_icon()
        self.root.after(300, self.apply_window_icon)

        # Aplicar tema
        theme_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "themes", "modern_dark.json")
        if os.path.exists(theme_path):
            ctk.set_default_color_theme(theme_path)

        # Centralizar
        self.root.update_idletasks()
        width = 900
        height = 720
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
        self.root.minsize(800, 650)
    
    def load_translations(self):
        """Carrega as traduções"""
        config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "app_config.json")
        default_lang = "en-US"
        
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    app_config = json.load(f)
                    default_lang = app_config.get("language", "en-US")
            except:
                pass
        
        self.current_language = default_lang
        
        translations_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "translations.json")
        try:
            with open(translations_path, 'r', encoding='utf-8') as f:
                all_translations = json.load(f)
                self.translations = all_translations.get(self.current_language, all_translations["en-US"])
        except Exception as e:
            print(f"Error loading translations: {e}")
            self.translations = {
                "app_title": "AutoInput Pro",
                "app_subtitle": "Automation Suite",
                "common": {"close": "Close"},
                "menu": {"file": "File", "settings": "Settings", "help": "Help"},
                "status": {"ready": "Ready"}
            }
    
    def load_menu_config(self):
        """Carrega configuração do menu"""
        t = self.translations
        
        return {
            t["menu"]["file"]: {
                "enabled": True,
                "items": [
                    {"label": t["menu_items"]["save_config"], "action": "save_config", "enabled": True},
                    {"label": t["menu_items"]["load_config"], "action": "load_config", "enabled": True},
                    {"separator": True},
                    {"label": t["menu_items"]["export_settings"], "action": "export_settings", "enabled": True},
                    {"label": t["menu_items"]["import_settings"], "action": "import_settings", "enabled": True},
                    {"separator": True},
                    {"label": t["menu_items"]["exit"], "action": "exit_app", "enabled": True}
                ]
            },
            t["menu"]["edit"]: {
                "enabled": True,
                "items": [
                    {"label": t["menu_items"]["preferences"], "action": "open_preferences", "enabled": True},
                    {"separator": True},
                    {"label": t["menu_items"]["clear_mouse"], "action": "clear_mouse", "enabled": True},
                    {"label": t["menu_items"]["clear_keyboard"], "action": "clear_keyboard", "enabled": True}
                ]
            },
            t["menu"]["view"]: {
                "enabled": True,
                "items": [
                    {"label": t["menu_items"]["toggle_fullscreen"], "action": "toggle_fullscreen", "enabled": True},
                    {"separator": True},
                    {"label": t["menu_items"]["switch_mouse"], "action": "switch_mouse", "enabled": True},
                    {"label": t["menu_items"]["switch_keyboard"], "action": "switch_keyboard", "enabled": True}
                ]
            },
            t["menu"]["automation"]: {
                "enabled": True,
                "items": [
                    {"label": t["menu_items"]["start_all"], "action": "start_all", "enabled": True},
                    {"label": t["menu_items"]["stop_all"], "action": "stop_all_menu", "enabled": True},
                    {"separator": True},
                    {"label": t["menu_items"]["quick_mouse"], "action": "quick_mouse", "enabled": True},
                    {"label": t["menu_items"]["quick_keyboard"], "action": "quick_keyboard", "enabled": True}
                ]
            },
            t["menu"]["settings"]: {
                "enabled": True,
                "items": [
                    {"label": t["menu_items"]["language"], "action": "change_language", "enabled": True}
                ]
            },
            t["menu"]["help"]: {
                "enabled": True,
                "items": [
                    {"label": t["menu_items"]["documentation"], "action": "open_docs", "enabled": True},
                    {"label": t["menu_items"]["shortcuts"], "action": "show_shortcuts", "enabled": True},
                    {"separator": True},
                    {"label": t["menu_items"]["about"], "action": "show_about", "enabled": True}
                ]
            }
        }
    
    def create_widgets(self):
        """Cria todos os widgets da interface"""
        main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Inicializar módulos
        self.dialogs = Dialogs(self.root, self.translations, self)
        self.menu_bar = MenuBar(main_container, self.translations, self)
        
        # Criar menu
        self.menu_bar.create(self.menu_config)
        
        # Header
        self.create_header(main_container)
        
        # Content area com tabs
        content_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        self.tabview = ctk.CTkTabview(content_frame, corner_radius=0, border_width=0)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=(10, 0))
        
        # Criar abas
        tab_mouse = self.tabview.add(self.translations["tabs"]["auto_click"])
        tab_keyboard = self.tabview.add(self.translations["tabs"]["auto_keyboard"])
        
        # Inicializar tabs
        self.mouse_tab = MouseTab(tab_mouse, self.translations, self.auto_clicker, self.window_manager)
        self.mouse_tab.create()
        
        self.keyboard_tab = KeyboardTab(tab_keyboard, self.translations, self.auto_keyboard, self.window_manager)
        self.keyboard_tab.create()
        
        # Footer
        self.create_footer()
        
        # Iniciar checkers de status
        self.root.after(100, self.check_automations_status)
    
    def create_header(self, parent):
        """Cria o header da aplicação"""
        header_frame = ctk.CTkFrame(parent, fg_color=("#2b2b2b", "#1a1a1a"), height=70, corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Título
        title_container = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_container.pack(side="left", padx=30, pady=10)
        
        ctk.CTkLabel(
            title_container,
            text=self.translations["app_title"],
            font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"),
            text_color=("#e8e8e8", "#d0d0d0")
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            title_container,
            text=self.translations["app_subtitle"],
            font=ctk.CTkFont(size=11),
            text_color=("#787880", "#6a6a6a")
        ).pack(anchor="w")
        
        # Status indicator
        status_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        status_frame.pack(side="right", padx=30)
        
        self.global_status_indicator = ctk.CTkLabel(
            status_frame,
            text="●",
            font=ctk.CTkFont(size=20),
            text_color=("#4ade80", "#22c55e")
        )
        self.global_status_indicator.pack(side="left", padx=(0, 8))
        
        self.global_status_text = ctk.CTkLabel(
            status_frame,
            text=self.translations["status"]["ready"],
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#e8e8e8", "#d0d0d0")
        )
        self.global_status_text.pack(side="left")
    
    def create_footer(self):
        """Cria o footer da aplicação"""
        footer_frame = ctk.CTkFrame(
            self.root,
            corner_radius=0,
            fg_color=("#2b2b2b", "#1a1a1a"),
            height=45
        )
        footer_frame.pack(fill="x", padx=0, pady=0, side="bottom")
        footer_frame.pack_propagate(False)
        
        ctk.CTkLabel(
            footer_frame,
            text=self.translations["footer"]["text"],
            font=ctk.CTkFont(size=11),
            text_color=("#787880", "#6a6a6a")
        ).pack(pady=15)
    
    def check_automations_status(self):
        """Verifica status das automações"""
        # Verificar mouse
        if not self.auto_clicker.is_clicking and self.mouse_tab:
            self.mouse_tab.update_stopped()
        
        # Verificar keyboard
        if not self.auto_keyboard.is_running and self.keyboard_tab:
            self.keyboard_tab.update_stopped()
        
        # Atualizar status global
        if not self.auto_clicker.is_clicking and not self.auto_keyboard.is_running:
            self.update_global_status(self.translations["status"]["ready"], ("#4ade80", "#22c55e"))
        
        # Continuar verificando
        self.root.after(100, self.check_automations_status)
    
    def update_global_status(self, status_text, color):
        """Atualiza o indicador de status global"""
        self.global_status_text.configure(text=status_text)
        self.global_status_indicator.configure(text_color=color)
    
    def on_key_press(self, key):
        """Listener para tecla de parada"""
        if key == self.stop_key:
            self.stop_all()
        elif self.keyboard_tab and self.keyboard_tab.is_capturing_key:
            self.keyboard_tab.capture_key(key)
    
    # === Ações do Menu ===
    
    def save_configuration(self):
        """Salva a configuração atual"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[(self.translations["file_dialogs"]["json_files"], "*.json"), (self.translations["file_dialogs"]["all_files"], "*.*")],
            title=self.translations["file_dialogs"]["save_config_title"]
        )
        
        if filename:
            config = {
                "mouse": self.mouse_tab.get_config(),
                "keyboard": self.keyboard_tab.get_config()
            }
            
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(config, f, indent=2)
                messagebox.showinfo(self.translations["dialog_titles"]["success"], self.translations["messages"]["config_saved"])
            except Exception as e:
                messagebox.showerror(self.translations["dialog_titles"]["error"], self.translations["messages"]["save_error"].format(error=e))
    
    def load_configuration(self):
        """Carrega uma configuração salva"""
        filename = filedialog.askopenfilename(
            filetypes=[(self.translations["file_dialogs"]["json_files"], "*.json"), (self.translations["file_dialogs"]["all_files"], "*.*")],
            title=self.translations["file_dialogs"]["load_config_title"]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                if "mouse" in config:
                    self.mouse_tab.set_config(config["mouse"])
                
                if "keyboard" in config:
                    self.keyboard_tab.set_config(config["keyboard"])
                
                messagebox.showinfo(self.translations["dialog_titles"]["success"], self.translations["messages"]["config_loaded"])
            except Exception as e:
                messagebox.showerror(self.translations["dialog_titles"]["error"], self.translations["messages"]["load_error"].format(error=e))
    
    def export_settings(self):
        """Exporta todas as configurações"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[(self.translations["file_dialogs"]["json_files"], "*.json"), (self.translations["file_dialogs"]["all_files"], "*.*")],
            title=self.translations["file_dialogs"]["export_settings_title"]
        )
        
        if filename:
            settings = {
                "menu_config": self.menu_config,
                "theme": self.current_theme,
                "window_size": [self.root.winfo_width(), self.root.winfo_height()]
            }
            
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(settings, f, indent=2)
                messagebox.showinfo(self.translations["dialog_titles"]["success"], self.translations["messages"]["settings_exported"])
            except Exception as e:
                messagebox.showerror(self.translations["dialog_titles"]["error"], self.translations["messages"]["export_error"].format(error=e))
    
    def import_settings(self):
        """Importa configurações completas"""
        filename = filedialog.askopenfilename(
            filetypes=[(self.translations["file_dialogs"]["json_files"], "*.json"), (self.translations["file_dialogs"]["all_files"], "*.*")],
            title=self.translations["file_dialogs"]["import_settings_title"]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                if "menu_config" in settings:
                    self.menu_config = settings["menu_config"]
                    self.save_menu_config()
                
                messagebox.showinfo(self.translations["dialog_titles"]["success"], self.translations["messages"]["settings_imported"])
            except Exception as e:
                messagebox.showerror(self.translations["dialog_titles"]["error"], self.translations["messages"]["import_error"].format(error=e))
    
    def save_menu_config(self):
        """Salva a configuração do menu"""
        config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config")
        os.makedirs(config_dir, exist_ok=True)
        
        config_path = os.path.join(config_dir, "menu_config.json")
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(self.menu_config, f, indent=2)
        except Exception as e:
            messagebox.showerror(self.translations["dialog_titles"]["error"], self.translations["messages"]["menu_config_error"].format(error=e))
    
    def open_preferences(self):
        """Abre preferências"""
        self.dialogs.show_preferences()
    
    def clear_mouse_settings(self):
        """Limpa configurações do mouse"""
        self.mouse_tab.clear_settings()
        messagebox.showinfo(self.translations["dialog_titles"]["success"], self.translations["messages"]["mouse_cleared"])
    
    def clear_keyboard_settings(self):
        """Limpa configurações do teclado"""
        self.keyboard_tab.clear_settings()
        messagebox.showinfo(self.translations["dialog_titles"]["success"], self.translations["messages"]["keyboard_cleared"])
    
    def toggle_fullscreen(self):
        """Alterna modo fullscreen"""
        current = self.root.attributes('-fullscreen')
        self.root.attributes('-fullscreen', not current)
    
    def start_all_automations(self):
        """Inicia todas as automações"""
        if not self.auto_clicker.is_clicking:
            self.mouse_tab.toggle_clicking()
        if not self.auto_keyboard.is_running and self.auto_keyboard.keys_sequence:
            self.keyboard_tab.toggle_auto_keyboard()
    
    def quick_mouse_click(self):
        """Inicia clique rápido"""
        if not self.auto_clicker.is_clicking:
            self.mouse_tab.click_interval.set(0.5)
            self.mouse_tab.update_interval_label(0.5)
            self.mouse_tab.toggle_clicking()
    
    def quick_keyboard_sequence(self):
        """Inicia sequência rápida"""
        if self.auto_keyboard.keys_sequence and not self.auto_keyboard.is_running:
            self.keyboard_tab.keyboard_interval.set(0.05)
            self.keyboard_tab.update_keyboard_interval_label(0.05)
            self.keyboard_tab.toggle_auto_keyboard()
    
    def open_documentation(self):
        """Abre documentação"""
        doc_window = DocumentationWindow(self.root, self.translations)
        doc_window.show()
        if doc_window.window:
            doc_window.window.lift()
            doc_window.window.focus()
    
    def show_language_selector(self):
        """Mostra seletor de idioma"""
        self.dialogs.show_language_selector()
    
    def show_keyboard_shortcuts(self):
        """Mostra atalhos"""
        self.dialogs.show_keyboard_shortcuts()
    
    def show_about_dialog(self):
        """Mostra diálogo sobre"""
        self.dialogs.show_about()
    
    def stop_all(self):
        """Para todas as ações"""
        self.auto_clicker.stop()
        self.auto_keyboard.stop()
        if self.keyboard_tab:
            self.keyboard_tab.is_capturing_key = False
            self.keyboard_tab.btn_capture_key.configure(
                text=self.translations["keyboard_settings"]["add_key"],
                state="normal"
            )
            self.keyboard_tab.capture_status.configure(
                text=self.translations["keyboard_settings"]["ready_capture"],
                text_color=("#787880", "#6a6a6a")
            )
    
    # === Gerenciamento de Estado ===
    
    def save_current_state(self):
        """Salva o estado atual"""
        state = {
            "mouse": self.mouse_tab.get_config(),
            "keyboard": self.keyboard_tab.get_config(),
            "window": {
                "width": self.root.winfo_width(),
                "height": self.root.winfo_height()
            }
        }
        
        config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config")
        os.makedirs(config_dir, exist_ok=True)
        
        state_path = os.path.join(config_dir, "last_state.json")
        try:
            with open(state_path, 'w', encoding='utf-8') as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            print(f"Error saving state: {e}")
    
    def load_last_state(self):
        """Carrega o último estado salvo"""
        state_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "last_state.json")
        
        if os.path.exists(state_path):
            try:
                with open(state_path, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                
                if "mouse" in state:
                    self.mouse_tab.set_config(state["mouse"])
                
                if "keyboard" in state:
                    self.keyboard_tab.set_config(state["keyboard"])
                
                os.remove(state_path)
            except Exception as e:
                print(f"Error loading state: {e}")
    
    def save_language_config(self, language):
        """Salva configuração de idioma"""
        config_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config")
        os.makedirs(config_dir, exist_ok=True)
        
        config_path = os.path.join(config_dir, "app_config.json")
        config = {"language": language}
        
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2)
        except Exception as e:
            print(f"Error saving language config: {e}")
    
    def on_closing(self):
        """Fecha a aplicação"""
        self.auto_clicker.stop()
        self.auto_keyboard.stop()
        self.listener.stop()
        self.root.destroy()
