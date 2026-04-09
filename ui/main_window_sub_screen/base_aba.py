# ui/main_window/base_aba.py
from tkinter import ttk
from abc import ABC, abstractmethod

class BaseAba(ttk.Frame, ABC):
    """
    Classe base que todas as abas herdam.
    Fornece estrutura comum e métodos obrigatórios.
    """
    
    def __init__(self, parent, cores, fontes):
        super().__init__(parent)
        self.cores = cores
        self.fontes = fontes
        self._construir()
    
    @abstractmethod
    def _construir(self):
        """
        Método abstrato - cada aba deve implementar sua própria interface.
        Chamado automaticamente no __init__.
        """
        pass
    
    def atualizar(self):
        """
        Opcional: recarrega dados da aba.
        Pode ser sobrescrito por cada aba.
        """
        pass
    
    def limpar_filtros(self):
        """
        Opcional: limpa filtros da aba.
        Pode ser sobrescrito por cada aba.
        """
        pass