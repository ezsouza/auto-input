"""
Window Selector - Componente GUI para seleção de janelas
Interface visual para escolher janelas/aplicativos alvo
"""
import customtkinter as ctk


class WindowSelector(ctk.CTkToplevel):
    """Janela de seleção visual de processos/janelas"""
    
    def __init__(self, parent, window_manager):
        super().__init__(parent)
        
        self.window_manager = window_manager
        self.selected_window = None
        
        # Configurar janela
        self.title("Select Target Window")
        self.geometry("850x650")
        
        # Centralizar
        self.update_idletasks()
        width = 850
        height = 650
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')
        self.minsize(750, 550)
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        self.create_widgets()
        self.load_windows()
    
    def create_widgets(self):
        # Header
        header_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a1a"), corner_radius=0, height=90)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=30, pady=20)
        
        title_label = ctk.CTkLabel(
            header_content,
            text=self.translations["target_window"]["selector_title"],
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            anchor="w"
        )
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            header_content,
            text=self.translations["target_window"]["selector_subtitle"],
            font=ctk.CTkFont(size=12),
            text_color=("#787880", "#6a6a6a"),
            anchor="w"
        )
        subtitle_label.pack(anchor="w", pady=(5, 0))
        
        # Frame de janelas com scroll
        self.windows_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.windows_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Botões de ação
        action_frame = ctk.CTkFrame(self, fg_color=("#2b2b2b", "#1a1a1a"), corner_radius=0, height=70)
        action_frame.pack(fill="x", padx=0, pady=0, side="bottom")
        action_frame.pack_propagate(False)
        
        btn_container = ctk.CTkFrame(action_frame, fg_color="transparent")
        btn_container.pack(fill="x", padx=30, pady=15)
        
        btn_refresh = ctk.CTkButton(
            btn_container,
            text=self.translations["target_window"]["refresh"],
            command=self.load_windows,
            width=120,
            height=40,
            corner_radius=6,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        btn_refresh.pack(side="left", padx=(0, 10))
        
        btn_cancel = ctk.CTkButton(
            btn_container,
            text=self.translations["common"]["cancel"],
            command=self.cancel,
            width=120,
            height=40,
            corner_radius=6,
            fg_color=("#3d3d3d", "#2a2a2a"),
            hover_color=("#4a4a4a", "#333333"),
            font=ctk.CTkFont(size=13, weight="bold")
        )
        btn_cancel.pack(side="right")
    
    def load_windows(self):
        """Carrega todas as janelas disponíveis"""
        # Limpa frame
        for widget in self.windows_frame.winfo_children():
            widget.destroy()
        
        # Adiciona opção "Qualquer Janela"
        self.add_window_card(None, "Any Window (Default)", "Run on any active window", None)
        
        # Carrega janelas
        valid_windows = self.window_manager.get_all_windows()
        
        for window in valid_windows:
            try:
                hwnd = window._hWnd
                thumbnail = self.window_manager.get_window_thumbnail(hwnd)
                
                self.add_window_card(window, window.title, f"Aplicativo: {window.title[:50]}", thumbnail)
            except:
                continue
    
    def add_window_card(self, window, title, description, thumbnail):
        """Adiciona um card de janela"""
        # Frame do card
        card = ctk.CTkFrame(
            self.windows_frame,
            corner_radius=8,
            fg_color=("#242424", "#161616"),
            height=100
        )
        card.pack(fill="x", pady=8, padx=5)
        
        # Frame interno
        inner_frame = ctk.CTkFrame(card, fg_color="transparent")
        inner_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Frame esquerdo (thumbnail)
        left_frame = ctk.CTkFrame(
            inner_frame,
            fg_color=("#2b2b2b", "#1a1a1a"),
            width=120,
            height=70,
            corner_radius=6
        )
        left_frame.pack(side="left", padx=(0, 20))
        left_frame.pack_propagate(False)
        
        if thumbnail:
            try:
                ctk_image = ctk.CTkImage(light_image=thumbnail, dark_image=thumbnail, size=(120, 70))
                img_label = ctk.CTkLabel(left_frame, image=ctk_image, text="")
                img_label.pack(expand=True)
            except:
                icon_label = ctk.CTkLabel(left_frame, text="◆", font=ctk.CTkFont(size=32))
                icon_label.pack(expand=True)
        else:
            icon = "○" if window is None else "◆"
            icon_label = ctk.CTkLabel(left_frame, text=icon, font=ctk.CTkFont(size=32))
            icon_label.pack(expand=True)
        
        # Frame direito (info e botão)
        right_frame = ctk.CTkFrame(inner_frame, fg_color="transparent")
        right_frame.pack(side="left", fill="both", expand=True)
        
        # Título
        title_label = ctk.CTkLabel(
            right_frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w"
        )
        title_label.pack(fill="x")
        
        # Descrição
        desc_label = ctk.CTkLabel(
            right_frame,
            text=description,
            font=ctk.CTkFont(size=11),
            text_color=("#787880", "#6a6a6a"),
            anchor="w"
        )
        desc_label.pack(fill="x", pady=(5, 12))
        
        # Botão selecionar
        btn_select = ctk.CTkButton(
            right_frame,
            text=self.translations["target_window"]["select"],
            command=lambda w=window: self.select_window(w),
            width=100,
            height=32,
            corner_radius=6,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        btn_select.pack(anchor="w")
    
    def select_window(self, window):
        """Seleciona uma janela e fecha o diálogo"""
        self.selected_window = window
        self.grab_release()
        self.destroy()
    
    def cancel(self):
        """Cancela a seleção"""
        self.selected_window = None
        self.grab_release()
        self.destroy()
