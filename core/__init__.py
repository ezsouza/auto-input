"""
Core - Módulo de funcionalidades do AutoInput
Contém toda a lógica de negócio e operações de backend
"""

from .window_manager import WindowManager
from .auto_clicker import AutoClicker
from .auto_keyboard import AutoKeyboard

__all__ = ['WindowManager', 'AutoClicker', 'AutoKeyboard']
