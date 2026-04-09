# ui/main_window/aba_dashboard.py
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

import database.excel_handler as db
from ui.main_window_sub_screen.base_aba import BaseAba


class AbaDashboard(BaseAba):
    """Aba de Dashboard com resumo e próximos aniversários"""
    
    def __init__(self, parent, cores, fontes, agendador=None):
        super().__init__(parent, cores, fontes)
        self.agendador = agendador
        self._construir()
    
    def _construir(self):
        """Constrói toda a interface do dashboard"""
        frame = self  # self já é o Frame (herda de BaseAba)
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=2)
        frame.rowconfigure(1, weight=1)

        # Título
        ttk.Label(frame, text="Dashboard", style="Title.TLabel").grid(
            row=0, column=0, columnspan=2, padx=16, pady=(16, 8), sticky="w"
        )

        # Cards de totais (coluna esquerda)
        frame_cards = ttk.Frame(frame, style="Card.TFrame")
        frame_cards.grid(row=1, column=0, padx=(16, 8), pady=8, sticky="nsew")

        self.lbl_total_membros = self._criar_card(frame_cards, "👥 Total de Membros", "—", row=0)
        self.lbl_total_parentes = self._criar_card(frame_cards, "👨‍👩‍👧 Total de Parentes", "—", row=1)
        self.lbl_aniversarios_hoje = self._criar_card(frame_cards, "🎂 Aniversários Hoje", "—", row=2)

        # Botão de atualizar
        ttk.Button(
            frame_cards,
            text="🔄 Atualizar",
            style="Neutral.TButton",
            command=self._atualizar_dashboard
        ).grid(row=3, column=0, pady=12, padx=16, sticky="ew")

        ttk.Button(
            frame_cards,
            text="📤 Enviar Agora",
            style="Primary.TButton",
            command=self._enviar_agora
        ).grid(row=4, column=0, pady=4, padx=16, sticky="ew")

        # Lista de próximos aniversários (coluna direita)
        frame_prox = ttk.LabelFrame(frame, text=" 📅 Próximos Aniversários (30 dias) ")
        frame_prox.grid(row=1, column=1, padx=(8, 16), pady=8, sticky="nsew")
        frame_prox.columnconfigure(0, weight=1)
        frame_prox.rowconfigure(0, weight=1)

        cols = ("nome", "tipo", "data", "faltam", "membro")
        self.tree_dashboard = ttk.Treeview(frame_prox, columns=cols, show="headings", height=15)
        self.tree_dashboard.heading("nome", text="Nome")
        self.tree_dashboard.heading("tipo", text="Tipo")
        self.tree_dashboard.heading("data", text="Data")
        self.tree_dashboard.heading("faltam", text="Faltam")
        self.tree_dashboard.heading("membro", text="Membro")
        self.tree_dashboard.column("nome", width=200)
        self.tree_dashboard.column("tipo", width=70, anchor="center")
        self.tree_dashboard.column("data", width=60, anchor="center")
        self.tree_dashboard.column("faltam", width=70, anchor="center")
        self.tree_dashboard.column("membro", width=180)

        sb = ttk.Scrollbar(frame_prox, orient="vertical", command=self.tree_dashboard.yview)
        self.tree_dashboard.configure(yscrollcommand=sb.set)
        self.tree_dashboard.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")

        # Carrega dados ao abrir
        self._atualizar_dashboard()

    def _criar_card(self, parent, titulo: str, valor: str, row: int) -> tk.Label:
        """Cria um card de estatística e retorna o label do valor."""
        f = ttk.Frame(parent, style="Card.TFrame", padding=10)
        f.grid(row=row, column=0, padx=16, pady=6, sticky="ew")

        tk.Label(f, text=titulo,
                 bg=self.cores["bg_secundario"],
                 fg=self.cores["fg_subtexto"],
                 font=self.fontes["pequeno"]).pack(anchor="w")

        lbl = tk.Label(f, text=valor,
                       bg=self.cores["bg_secundario"],
                       fg=self.cores["destaque"],
                       font=("Segoe UI", 22, "bold"))
        lbl.pack(anchor="w")
        return lbl

    def _atualizar_dashboard(self) -> None:
        """Recarrega todos os dados do dashboard."""
        membros = db.listar_membros()
        parentes = db.listar_parentes()
        hoje = db.obter_aniversariantes_hoje()

        self.lbl_total_membros.config(text=str(len(membros)))
        self.lbl_total_parentes.config(text=str(len(parentes)))
        self.lbl_aniversarios_hoje.config(text=str(len(hoje)))

        # Atualiza lista de próximos
        for item in self.tree_dashboard.get_children():
            self.tree_dashboard.delete(item)

        proximos = db.obter_proximos_aniversarios(30)
        for p in proximos:
            faltam = "HOJE!" if p["faltam_dias"] == 0 else f"{p['faltam_dias']}d"
            tag = "hoje" if p["faltam_dias"] == 0 else ""
            self.tree_dashboard.insert("", "end", values=(
                p["nome"], p["tipo"], p["data"], faltam, p["membro_nome"]
            ), tags=(tag,))

        self.tree_dashboard.tag_configure("hoje",
                                          background=self.cores["aviso"],
                                          foreground=self.cores["btn_fg"])

    def _enviar_agora(self) -> None:
        """Força execução imediata do envio de felicitações."""
        if self.agendador:
            self.agendador.executar_agora()
            messagebox.showinfo("FraterLink", "Verificação iniciada em background!")
        else:
            messagebox.showwarning("FraterLink", "Agendador não inicializado.")