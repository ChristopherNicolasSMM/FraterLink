# ui/main_window/__init__.py
"""Pacote com as abas da janela principal do FraterLink."""

from ui.main_window_sub_screen.base_aba import BaseAba
from ui.main_window_sub_screen.aba_dashboard import AbaDashboard
from ui.main_window_sub_screen.aba_membros import AbaMembros
from ui.main_window_sub_screen.aba_parentes import AbaParentes
from ui.main_window_sub_screen.aba_templates import AbaTemplates
from ui.main_window_sub_screen.aba_configuracoes import AbaConfiguracoes
from ui.main_window_sub_screen.aba_logs import AbaLogs

__all__ = [
    'BaseAba',
    'AbaDashboard',
    'AbaMembros',
    'AbaParentes',
    'AbaTemplates',
    'AbaConfiguracoes',
    'AbaLogs',
]