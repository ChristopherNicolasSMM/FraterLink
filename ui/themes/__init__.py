# ui/themes/__init__.py
"""Pacote de temas e estilos do FraterLink."""

from ui.themes.styles import EstilosApp
from ui.themes.dark_theme import CORES as DARK_CORES, FONTES as DARK_FONTES
from ui.themes.light_theme import CORES as LIGHT_CORES, FONTES as LIGHT_FONTES

__all__ = [
    'EstilosApp',
    'DARK_CORES',
    'DARK_FONTES', 
    'LIGHT_CORES',
    'LIGHT_FONTES'
]