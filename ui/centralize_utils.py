import tkinter as tk
from typing import Optional


def centralizar_janela(janela: tk.Tk | tk.Toplevel, largura: int, altura: int) -> None:
    """
    Centraliza uma janela no monitor.
    """
    # Obtém as dimensões da tela
    largura_tela = janela.winfo_screenwidth()
    altura_tela = janela.winfo_screenheight()
    
    # Calcula a posição x e y para centralizar
    x = (largura_tela - largura) // 2
    y = (altura_tela - altura) // 2
    
    # Define a geometria centralizada
    janela.geometry(f"{largura}x{altura}+{x}+{y}")

def centralizar_em_relacao_a(janela_filha: tk.Toplevel, janela_pai: tk.Tk | tk.Toplevel) -> None:
    """
    Centraliza uma janela filha (popup) em relação à janela pai.
    """
    # Atualiza as informações da janela pai
    janela_pai.update_idletasks()
    
    # Obtém a posição e tamanho da janela pai
    largura_pai = janela_pai.winfo_width()
    altura_pai = janela_pai.winfo_height()
    x_pai = janela_pai.winfo_x()
    y_pai = janela_pai.winfo_y()
    
    # Obtém o tamanho da janela filha
    largura_filha = janela_filha.winfo_reqwidth()
    altura_filha = janela_filha.winfo_reqheight()
    
    # Calcula a posição para centralizar em relação ao pai
    x = x_pai + (largura_pai - largura_filha) // 2
    y = y_pai + (altura_pai - altura_filha) // 2
    
    # Define a geometria centralizada
    janela_filha.geometry(f"+{x}+{y}")

def centralizar_janela_generica(janela: tk.Tk | tk.Toplevel) -> None:
    """
    Centraliza qualquer janela baseado no seu tamanho atual.
    """
    janela.update_idletasks()
    largura = janela.winfo_width()
    altura = janela.winfo_height()
    
    largura_tela = janela.winfo_screenwidth()
    altura_tela = janela.winfo_screenheight()
    
    x = (largura_tela - largura) // 2
    y = (altura_tela - altura) // 2
    
    janela.geometry(f"+{x}+{y}")

def centralizar_janela_na_tela(janela, largura=None, altura=None):
    """
    Centraliza uma janela na tela.
    Se largura/altura não forem fornecidos, usa o tamanho atual da janela.
    """
    janela.update_idletasks()
    
    if largura is None:
        largura = janela.winfo_width()
    if altura is None:
        altura = janela.winfo_height()
    
    largura_tela = janela.winfo_screenwidth()
    altura_tela = janela.winfo_screenheight()
    
    x = (largura_tela - largura) // 2
    y = (altura_tela - altura) // 2
    
    if largura > 0 and altura > 0:
        janela.geometry(f"{largura}x{altura}+{x}+{y}")
    else:
        janela.geometry(f"+{x}+{y}")