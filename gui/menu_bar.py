import customtkinter as ctk


class MenuBar:
    """Gerencia a barra de menu e suas ações"""
    
    def __init__(self, parent, translations, app):
        self.parent = parent
        self.translations = translations
        self.app = app
        self.menu_config = {}
        self.menu_buttons = {}
        self.active_menu = None
        self.menu_dropdown = None
    
    def create(self, menu_config):
        """Cria a barra de menu"""
        self.menu_config = menu_config
        
        menu_bar = ctk.CTkFrame(self.parent, fg_color=("#f0f0f0", "#0d0d0d"), height=35, corner_radius=0)
        menu_bar.pack(fill="x", padx=0, pady=0)
        menu_bar.pack_propagate(False)
        
        menu_container = ctk.CTkFrame(menu_bar, fg_color="transparent")
        menu_container.pack(side="left", padx=10)
        
        # Criar botões de menu
        for menu_name, menu_data in self.menu_config.items():
            if menu_data.get("enabled", True):
                btn = ctk.CTkButton(
                    menu_container,
                    text=menu_name,
                    width=80,
                    height=28,
                    corner_radius=4,
                    fg_color="transparent",
                    hover_color=("#e0e0e0", "#1a1a1a"),
                    text_color=("#2b2b2b", "#e8e8e8"),
                    font=ctk.CTkFont(size=12),
                    command=lambda m=menu_name: self.toggle_menu(m)
                )
                btn.pack(side="left", padx=2)
                self.menu_buttons[menu_name] = btn
        
        return menu_bar
    
    def toggle_menu(self, menu_name):
        """Abre ou fecha o menu dropdown"""
        if self.active_menu and self.menu_dropdown:
            self.menu_dropdown.destroy()
            if self.active_menu == menu_name:
                self.active_menu = None
                return
        
        self.active_menu = menu_name
        self.show_menu_dropdown(menu_name)
    
    def show_menu_dropdown(self, menu_name):
        """Mostra o dropdown do menu"""
        if self.menu_dropdown:
            self.menu_dropdown.destroy()
        
        # Pegar posição do botão
        btn = self.menu_buttons[menu_name]
        root = self.app.root
        x = btn.winfo_rootx() - root.winfo_rootx()
        y = btn.winfo_rooty() - root.winfo_rooty() + btn.winfo_height()
        
        # Criar dropdown
        self.menu_dropdown = ctk.CTkFrame(
            root,
            fg_color=("#ffffff", "#1a1a1a"),
            border_width=1,
            border_color=("#d0d0d0", "#3d3d3d"),
            corner_radius=6
        )
        self.menu_dropdown.place(x=x, y=y)
        
        # Adicionar itens do menu
        menu_items = self.menu_config[menu_name].get("items", [])
        for item in menu_items:
            if not item.get("enabled", True):
                continue
                
            if item.get("separator"):
                separator = ctk.CTkFrame(
                    self.menu_dropdown,
                    height=1,
                    fg_color=("#d0d0d0", "#3d3d3d")
                )
                separator.pack(fill="x", padx=10, pady=5)
            else:
                item_btn = ctk.CTkButton(
                    self.menu_dropdown,
                    text=item["label"],
                    width=200,
                    height=32,
                    corner_radius=4,
                    fg_color="transparent",
                    hover_color=("#e8e8e8", "#242424"),
                    text_color=("#2b2b2b", "#e8e8e8"),
                    anchor="w",
                    font=ctk.CTkFont(size=12),
                    command=lambda a=item["action"]: self.execute_action(a)
                )
                item_btn.pack(fill="x", padx=5, pady=2)
        
        # Bind para fechar o menu ao clicar fora
        root.bind("<Button-1>", self.close_menu_on_click, add="+")
    
    def close_menu_on_click(self, event):
        """Fecha o menu ao clicar fora"""
        if self.menu_dropdown:
            widget = event.widget
            if not str(widget).startswith(str(self.menu_dropdown)):
                self.menu_dropdown.destroy()
                self.active_menu = None
                self.app.root.unbind("<Button-1>")
    
    def execute_action(self, action):
        """Executa a ação do menu"""
        # Fechar o dropdown
        if self.menu_dropdown:
            self.menu_dropdown.destroy()
            self.active_menu = None
        
        # Mapa de ações
        action_map = {
            "save_config": self.app.save_configuration,
            "load_config": self.app.load_configuration,
            "export_settings": self.app.export_settings,
            "import_settings": self.app.import_settings,
            "exit_app": self.app.on_closing,
            "open_preferences": self.app.open_preferences,
            "clear_mouse": self.app.clear_mouse_settings,
            "clear_keyboard": self.app.clear_keyboard_settings,
            "toggle_fullscreen": self.app.toggle_fullscreen,
            "switch_mouse": lambda: self.app.tabview.set(self.translations["tabs"]["auto_click"]),
            "switch_keyboard": lambda: self.app.tabview.set(self.translations["tabs"]["auto_keyboard"]),
            "start_all": self.app.start_all_automations,
            "stop_all_menu": self.app.stop_all,
            "quick_mouse": self.app.quick_mouse_click,
            "quick_keyboard": self.app.quick_keyboard_sequence,
            "change_language": self.app.show_language_selector,
            "open_docs": self.app.open_documentation,
            "show_shortcuts": self.app.show_keyboard_shortcuts,
            "show_about": self.app.show_about_dialog
        }
        
        if action in action_map:
            action_map[action]()
