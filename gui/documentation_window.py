import customtkinter as ctk


class DocumentationWindow:
    """Janela de documentação integrada"""
    
    def __init__(self, parent, translations):
        self.parent = parent
        self.translations = translations
        self.window = None
        
    def show(self):
        """Mostra a janela de documentação"""
        if self.window and self.window.winfo_exists():
            self.window.lift()
            self.window.focus()
            return
        
        self.window = ctk.CTkToplevel(self.parent)
        self.window.title(self.translations["documentation"]["title"])
        self.window.geometry("900x650")
        self.window.transient(self.parent)
        
        # Centralizar
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - 450
        y = (self.window.winfo_screenheight() // 2) - 325
        self.window.geometry(f'900x650+{x}+{y}')
        self.window.minsize(800, 600)
        
        # Garantir que apareça na frente
        self.window.lift()
        self.window.focus()
        
        self.create_widgets()
    
    def create_widgets(self):
        """Cria os widgets da documentação"""
        # Header
        header_frame = ctk.CTkFrame(
            self.window,
            fg_color=("#2b2b2b", "#1a1a1a"),
            height=80,
            corner_radius=0
        )
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        title_container = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_container.pack(side="left", padx=30, pady=15)
        
        header = ctk.CTkLabel(
            title_container,
            text=self.translations["documentation"]["title"],
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color=("#e8e8e8", "#d0d0d0")
        )
        header.pack(anchor="w")
        
        subtitle = ctk.CTkLabel(
            title_container,
            text=self.translations["documentation"]["subtitle"],
            font=ctk.CTkFont(size=11),
            text_color=("#787880", "#6a6a6a")
        )
        subtitle.pack(anchor="w")
        
        # Content
        content_frame = ctk.CTkFrame(self.window, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        
        # TabView para diferentes seções
        tabview = ctk.CTkTabview(content_frame, corner_radius=8)
        tabview.pack(fill="both", expand=True)
        
        # Criar abas
        docs = self.translations["documentation"]
        
        tab_overview = tabview.add(docs["tabs"]["overview"])
        tab_features = tabview.add(docs["tabs"]["features"])
        tab_usage = tabview.add(docs["tabs"]["usage"])
        tab_menu = tabview.add(docs["tabs"]["menu"])
        tab_shortcuts = tabview.add(docs["tabs"]["shortcuts"])
        tab_customization = tabview.add(docs["tabs"]["customization"])
        
        # Preencher conteúdo
        self.create_overview_tab(tab_overview)
        self.create_features_tab(tab_features)
        self.create_usage_tab(tab_usage)
        self.create_menu_tab(tab_menu)
        self.create_shortcuts_tab(tab_shortcuts)
        self.create_customization_tab(tab_customization)
        
        # Footer
        footer_frame = ctk.CTkFrame(
            self.window,
            fg_color=("#2b2b2b", "#1a1a1a"),
            height=50,
            corner_radius=0
        )
        footer_frame.pack(fill="x", padx=0, pady=0)
        footer_frame.pack_propagate(False)
        
        close_btn = ctk.CTkButton(
            footer_frame,
            text=self.translations["common"]["close"],
            command=self.window.destroy,
            width=120,
            height=36,
            corner_radius=6,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        close_btn.pack(pady=7)
    
    def create_scrollable_content(self, parent):
        """Cria um frame scrollable para conteúdo"""
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        return scroll_frame
    
    def add_section_title(self, parent, text):
        """Adiciona um título de seção"""
        label = ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        label.pack(fill="x", pady=(10, 5))
    
    def add_section_text(self, parent, text):
        """Adiciona texto de seção"""
        label = ctk.CTkLabel(
            parent,
            text=text,
            font=ctk.CTkFont(size=13),
            anchor="w",
            justify="left",
            wraplength=800
        )
        label.pack(fill="x", pady=(0, 10), padx=10)
    
    def add_bullet_point(self, parent, text):
        """Adiciona um bullet point"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=2, padx=20)
        
        bullet = ctk.CTkLabel(
            frame,
            text="•",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=20
        )
        bullet.pack(side="left")
        
        label = ctk.CTkLabel(
            frame,
            text=text,
            font=ctk.CTkFont(size=12),
            anchor="w",
            justify="left",
            wraplength=750
        )
        label.pack(side="left", fill="x", expand=True)
    
    def add_code_block(self, parent, text):
        """Adiciona um bloco de código"""
        textbox = ctk.CTkTextbox(
            parent,
            height=100,
            font=ctk.CTkFont(family="Consolas", size=11),
            fg_color=("#2b2b2b", "#1a1a1a"),
            border_width=1,
            border_color=("#3d3d3d", "#2a2a2a"),
            corner_radius=6
        )
        textbox.pack(fill="x", pady=5, padx=20)
        textbox.insert("1.0", text)
        textbox.configure(state="disabled")
    
    def create_overview_tab(self, parent):
        """Cria aba de visão geral"""
        scroll = self.create_scrollable_content(parent)
        docs = self.translations["documentation"]["content"]["overview"]
        
        self.add_section_title(scroll, docs["title"])
        self.add_section_text(scroll, docs["description"])
        
        self.add_section_title(scroll, docs["what_is"]["title"])
        self.add_section_text(scroll, docs["what_is"]["description"])
        
        self.add_section_title(scroll, docs["use_cases"]["title"])
        for use_case in docs["use_cases"]["items"]:
            self.add_bullet_point(scroll, use_case)
    
    def create_features_tab(self, parent):
        """Cria aba de recursos"""
        scroll = self.create_scrollable_content(parent)
        docs = self.translations["documentation"]["content"]["features"]
        
        self.add_section_title(scroll, docs["title"])
        
        for feature in docs["items"]:
            self.add_section_title(scroll, feature["title"])
            self.add_section_text(scroll, feature["description"])
            if "features" in feature:
                for f in feature["features"]:
                    self.add_bullet_point(scroll, f)
    
    def create_usage_tab(self, parent):
        """Cria aba de uso"""
        scroll = self.create_scrollable_content(parent)
        docs = self.translations["documentation"]["content"]["usage"]
        
        self.add_section_title(scroll, docs["title"])
        
        for section in docs["sections"]:
            self.add_section_title(scroll, section["title"])
            self.add_section_text(scroll, section["description"])
            if "steps" in section:
                for step in section["steps"]:
                    self.add_bullet_point(scroll, step)
    
    def create_menu_tab(self, parent):
        """Cria aba de menu"""
        scroll = self.create_scrollable_content(parent)
        docs = self.translations["documentation"]["content"]["menu"]
        
        self.add_section_title(scroll, docs["title"])
        self.add_section_text(scroll, docs["description"])
        
        for menu in docs["menus"]:
            self.add_section_title(scroll, menu["name"])
            self.add_section_text(scroll, menu["description"])
            for item in menu["items"]:
                self.add_bullet_point(scroll, item)
    
    def create_shortcuts_tab(self, parent):
        """Cria aba de atalhos"""
        scroll = self.create_scrollable_content(parent)
        docs = self.translations["documentation"]["content"]["shortcuts"]
        
        self.add_section_title(scroll, docs["title"])
        self.add_section_text(scroll, docs["description"])
        
        # Criar tabela de atalhos
        for shortcut in docs["shortcuts"]:
            frame = ctk.CTkFrame(scroll, fg_color=("#2b2b2b", "#1a1a1a"), corner_radius=6)
            frame.pack(fill="x", pady=5, padx=20)
            
            key_label = ctk.CTkLabel(
                frame,
                text=shortcut["key"],
                font=ctk.CTkFont(size=13, weight="bold"),
                width=100,
                anchor="w"
            )
            key_label.pack(side="left", padx=15, pady=10)
            
            desc_label = ctk.CTkLabel(
                frame,
                text=shortcut["action"],
                font=ctk.CTkFont(size=12),
                anchor="w"
            )
            desc_label.pack(side="left", fill="x", expand=True, padx=10, pady=10)
    
    def create_customization_tab(self, parent):
        """Cria aba de customização"""
        scroll = self.create_scrollable_content(parent)
        docs = self.translations["documentation"]["content"]["customization"]
        
        self.add_section_title(scroll, docs["title"])
        self.add_section_text(scroll, docs["description"])
        
        for section in docs["sections"]:
            self.add_section_title(scroll, section["title"])
            self.add_section_text(scroll, section["description"])
            
            if "example" in section:
                self.add_code_block(scroll, section["example"])
            
            if "steps" in section:
                for step in section["steps"]:
                    self.add_bullet_point(scroll, step)
