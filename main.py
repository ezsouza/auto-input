"""
Auto Clicker e Macro Keyboard
Entry point da aplicação
"""
import customtkinter as ctk
import os
import sys
from gui import AutoClickerApp


def _base_dir():
    """Diretorio base dos recursos (funciona em dev e no .exe do PyInstaller)."""
    if getattr(sys, "frozen", False):
        # PyInstaller: recursos ficam em _MEIPASS (onefile) ou _internal (onedir)
        return getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


# Configurar tema e modo de cor
ctk.set_appearance_mode("dark")

# Carregar tema customizado
theme_path = os.path.join(_base_dir(), "themes", "modern_dark.json")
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
