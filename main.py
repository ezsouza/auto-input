"""
Auto Clicker e Macro Keyboard
Entry point da aplicação
"""
import customtkinter as ctk
import os
from gui import AutoClickerApp

# Configurar tema e modo de cor
ctk.set_appearance_mode("dark")

# Carregar tema customizado
theme_path = os.path.join(os.path.dirname(__file__), "themes", "modern_dark.json")
if os.path.exists(theme_path):
    ctk.set_default_color_theme(theme_path)
else:
    ctk.set_default_color_theme("blue")


def main():
    """Função principal que inicializa a aplicação"""
    root = ctk.CTk()
    app = AutoClickerApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
