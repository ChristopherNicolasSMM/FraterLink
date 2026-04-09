# ui/themes/styles.py
"""
Módulo de estilos para o FraterLink.
Gerencia temas, cores, fontes e configurações visuais comuns a toda aplicação.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional

from utils.logger import log
from ui.centralize_utils import centralizar_janela


class EstilosApp:
    """
    Classe central para gerenciamento de estilos da aplicação.
    Responsável por:
    - Carregar temas (dark/light)
    - Aplicar estilos ttk
    - Configurar cores de widgets específicos (Combobox, etc)
    - Configurar janela principal
    """
    
    def __init__(self, root: tk.Tk):
        """
        Inicializa o gerenciador de estilos.
        
        Args:
            root: Janela principal Tkinter
        """
        self.root = root
        self.cores = None
        self.fontes = None
        self.tema_atual = "dark"
    
    # ============================================================
    # CARREGAMENTO DE TEMAS
    # ============================================================
    
    def carregar_tema(self, tema: str) -> None:
        """
        Carrega o tema especificado (dark/light).
        
        Args:
            tema: "dark" ou "light"
        """
        if tema == "light":
            from ui.themes.light_theme import CORES, FONTES
        else:
            from ui.themes.dark_theme import CORES, FONTES
        
        self.cores = CORES
        self.fontes = FONTES
        self.tema_atual = tema
        log.info(f"Tema carregado: {tema}")
    
    # ============================================================
    # CONFIGURAÇÃO DA JANELA PRINCIPAL
    # ============================================================
    
    def configurar_janela(self, titulo: str = "FraterLink — Sistema de Felicitações Maçônicas",
                         largura: int = 1000, altura: int = 680) -> None:
        """
        Configura propriedades da janela raiz.
        
        Args:
            titulo: Título da janela
            largura: Largura padrão
            altura: Altura padrão
        """
        self.root.title(titulo)
        self.root.minsize(800, 550)
        
        # Centraliza a janela no monitor
        centralizar_janela(self.root, largura, altura)
        
        # Aplica cor de fundo (se tema já carregado)
        if self.cores:
            self.root.configure(bg=self.cores["bg_principal"])
        
        # Ícone (ignora se não existir)
        try:
            self.root.iconbitmap("assets/icon.ico")
        except Exception:
            pass
    
    # ============================================================
    # APLICAÇÃO DE ESTILOS TTK
    # ============================================================
    
    def aplicar_estilo_ttk(self) -> None:
        """
        Aplica estilos ttk consistentes com o tema atual.
        Deve ser chamado APÓS carregar o tema.
        """
        if not self.cores or not self.fontes:
            log.warning("Tema não carregado. Carregando tema padrão (dark)...")
            self.carregar_tema("dark")
        
        style = ttk.Style()
        style.theme_use("clam")
        
        c = self.cores
        f = self.fontes
        
        # --------------------------------------------------------
        # Frame / LabelFrame
        # --------------------------------------------------------
        style.configure("TFrame", background=c["bg_principal"])
        style.configure("Card.TFrame", background=c["bg_secundario"])
        style.configure("TLabelframe",
                        background=c["bg_secundario"],
                        foreground=c["fg_label"],
                        font=f["subtitulo"])
        style.configure("TLabelframe.Label",
                        background=c["bg_secundario"],
                        foreground=c["fg_label"],
                        font=f["subtitulo"])
        
        # --------------------------------------------------------
        # Labels
        # --------------------------------------------------------
        style.configure("TLabel",
                        background=c["bg_principal"],
                        foreground=c["fg_texto"],
                        font=f["normal"])
        style.configure("Card.TLabel",
                        background=c["bg_secundario"],
                        foreground=c["fg_texto"],
                        font=f["normal"])
        style.configure("Title.TLabel",
                        background=c["bg_principal"],
                        foreground=c["destaque"],
                        font=f["titulo"])
        style.configure("Subtitle.TLabel",
                        background=c["bg_secundario"],
                        foreground=c["fg_subtexto"],
                        font=f["subtitulo"])
        
        # --------------------------------------------------------
        # Botões
        # --------------------------------------------------------
        style.configure("Primary.TButton",
                        background=c["btn_bg"],
                        foreground=c["btn_fg"],
                        font=f["normal"],
                        padding=6)
        style.map("Primary.TButton",
                  background=[("active", c["destaque"])])
        
        style.configure("Danger.TButton",
                        background=c["btn_danger_bg"],
                        foreground=c["btn_danger_fg"],
                        font=f["normal"],
                        padding=6)
        style.map("Danger.TButton",
                  background=[("active", c["erro"])])
        
        style.configure("Neutral.TButton",
                        background=c["btn_neutral_bg"],
                        foreground=c["btn_neutral_fg"],
                        font=f["normal"],
                        padding=6)
        
        # --------------------------------------------------------
        # Notebook (abas)
        # --------------------------------------------------------
        style.configure("TNotebook",
                        background=c["bg_header"],
                        tabmargins=[2, 5, 2, 0])
        style.configure("TNotebook.Tab",
                        background=c["bg_header"],
                        foreground=c["fg_subtexto"],
                        font=f["normal"],
                        padding=[12, 5])
        style.map("TNotebook.Tab",
                  background=[("selected", c["bg_principal"])],
                  foreground=[("selected", c["destaque"])])
        
        # --------------------------------------------------------
        # Treeview (listas)
        # --------------------------------------------------------
        style.configure("Treeview",
                        background=c["treeview_bg"],
                        foreground=c["treeview_fg"],
                        fieldbackground=c["treeview_bg"],
                        font=f["normal"],
                        rowheight=26)
        style.configure("Treeview.Heading",
                        background=c["treeview_head"],
                        foreground=c["fg_label"],
                        font=f["pequeno"])
        style.map("Treeview",
                  background=[("selected", c["treeview_sel"])],
                  foreground=[("selected", c["btn_fg"])])
        
        # --------------------------------------------------------
        # Checkbutton
        # --------------------------------------------------------
        style.configure("TCheckbutton",
                        background=c["bg_principal"],
                        foreground=c["fg_texto"],
                        font=f["normal"])
        
        # --------------------------------------------------------
        # Scrollbar
        # --------------------------------------------------------
        style.configure("TScrollbar", background=c["borda"])
        
        # --------------------------------------------------------
        # Entry / Combobox
        # --------------------------------------------------------
        style.configure("TEntry",
                        fieldbackground=c["bg_input"],
                        foreground=c["fg_texto"],
                        font=f["normal"])
        
        style.configure("TCombobox",
                        fieldbackground=c["combobox_bg"],
                        background=c["combobox_bg"],
                        foreground=c["combobox_fg"],
                        selectbackground=c["combobox_select_bg"],
                        selectforeground=c["combobox_select_fg"],
                        font=f["normal"])
        
        style.map("TCombobox",
                  fieldbackground=[("readonly", c["combobox_readonly_bg"]),
                                   ("disabled", c["combobox_disabled_bg"])],
                  foreground=[("readonly", c["combobox_readonly_fg"]),
                              ("disabled", c["combobox_disabled_fg"])],
                  selectbackground=[("readonly", c["combobox_select_bg"])],
                  selectforeground=[("readonly", c["combobox_select_fg"])])
        
        style.configure("TCombobox.Listbox",
                        background=c["combobox_bg"],
                        foreground=c["combobox_fg"],
                        selectbackground=c["combobox_select_bg"],
                        selectforeground=c["combobox_select_fg"],
                        font=f["normal"])
        
        log.debug("Estilos ttk aplicados")
    
    # ============================================================
    # CONFIGURAÇÕES ESPECÍFICAS
    # ============================================================
    
    def configurar_cores_combobox(self) -> None:
        """
        Força configuração de cores do Combobox via option_add.
        Deve ser chamado APÓS aplicar os estilos.
        """
        if not self.cores:
            log.warning("Tema não carregado para configurar Combobox")
            return
        
        c = self.cores
        
        self.root.option_add("*TCombobox*Listbox.background", c["combobox_bg"])
        self.root.option_add("*TCombobox*Listbox.foreground", c["combobox_fg"])
        self.root.option_add("*TCombobox*Listbox.selectBackground", c["combobox_select_bg"])
        self.root.option_add("*TCombobox*Listbox.selectForeground", c["combobox_select_fg"])
        self.root.option_add("*TCombobox.fieldBackground", c["combobox_bg"])
        self.root.option_add("*TCombobox.foreground", c["combobox_fg"])
        
        log.debug("Cores do Combobox configuradas")
    
    # ============================================================
    # MÉTODOS DE ACESSO
    # ============================================================
    
    def get_cores(self) -> dict:
        """Retorna o dicionário de cores do tema atual."""
        return self.cores
    
    def get_fontes(self) -> dict:
        """Retorna o dicionário de fontes do tema atual."""
        return self.fontes
    
    def get_tema(self) -> str:
        """Retorna o nome do tema atual."""
        return self.tema_atual
    
    # ============================================================
    # MÉTODO DE CONFIGURAÇÃO COMPLETA
    # ============================================================
    
    def configurar_tudo(self, tema: str = "dark") -> None:
        """
        Executa toda a configuração de uma vez.
        
        Args:
            tema: "dark" ou "light"
        """
        self.carregar_tema(tema)
        self.configurar_janela()
        self.aplicar_estilo_ttk()
        self.configurar_cores_combobox()
        log.info("Estilos configurados completamente")
        

    def configurar_icone(self, caminho_ico: str = "assets/icons/fraterlink.ico") -> None:
        """
        Configura o ícone da aplicação em todos os lugares possíveis.
        
        Args:
            caminho_ico: Caminho para o arquivo .ico
        """
        import os
        import sys
        from tkinter import messagebox
        
        # Verifica se o arquivo existe
        if not os.path.exists(caminho_ico):
            log.warning(f"Ícone não encontrado: {caminho_ico}")
            return
        
        try:
            # 1. Ícone da janela principal (barra de título)
            self.root.iconbitmap(caminho_ico)
            
            # 2. Ícone para barra de tarefas e Alt+Tab (Windows)
            if sys.platform == "win32":
                # Carrega a imagem para iconphoto
                img = tk.PhotoImage(file=caminho_ico)
                self.root.iconphoto(True, img)
                # Mantém referência para não ser coletada
                self._icon_image = img
            
            log.info(f"Ícone configurado: {caminho_ico}")
            
        except Exception as e:
            log.error(f"Erro ao configurar ícone: {e}")        