# ui/main_window/aba_logs.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional

import database.excel_handler as db
from ui.main_window_sub_screen.base_aba import BaseAba


class AbaLogs(BaseAba):
    """Aba de histórico de envios"""
    
    def __init__(self, parent, cores, fontes):
        super().__init__(parent, cores, fontes)
        self._construir()
    
    def _construir(self):
        """Constrói toda a interface da aba logs"""
        frame = self  # self já é o Frame (herda de BaseAba)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        # Barra de ferramentas
        toolbar = ttk.Frame(frame)
        toolbar.grid(row=0, column=0, padx=12, pady=(12, 4), sticky="ew")
        ttk.Label(toolbar, text="Histórico de Envios", style="Title.TLabel").pack(side=tk.LEFT)
        
        ttk.Button(toolbar, text="🧹 Limpar Logs", style="Neutral.TButton",
                   command=self._limpar_logs).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="🔄 Atualizar", style="Neutral.TButton",
                   command=self._carregar_logs).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="💾 Exportar CSV", style="Primary.TButton",
                   command=self._exportar_logs).pack(side=tk.RIGHT, padx=4)

        # Treeview de logs
        frame_tree = ttk.Frame(frame)
        frame_tree.grid(row=1, column=0, padx=12, pady=8, sticky="nsew")
        frame_tree.columnconfigure(0, weight=1)
        frame_tree.rowconfigure(0, weight=1)

        cols = ("data_hora", "destinatario", "mensagem", "status", "detalhes")
        self.tree_logs = ttk.Treeview(frame_tree, columns=cols, show="headings")
        self.tree_logs.heading("data_hora", text="Data/Hora")
        self.tree_logs.heading("destinatario", text="Destinatário")
        self.tree_logs.heading("mensagem", text="Mensagem")
        self.tree_logs.heading("status", text="Status")
        self.tree_logs.heading("detalhes", text="Detalhes")
        self.tree_logs.column("data_hora", width=130, anchor="center")
        self.tree_logs.column("destinatario", width=180)
        self.tree_logs.column("mensagem", width=300)
        self.tree_logs.column("status", width=100, anchor="center")
        self.tree_logs.column("detalhes", width=200)

        sb_v = ttk.Scrollbar(frame_tree, orient="vertical", command=self.tree_logs.yview)
        sb_h = ttk.Scrollbar(frame_tree, orient="horizontal", command=self.tree_logs.xview)
        self.tree_logs.configure(yscrollcommand=sb_v.set, xscrollcommand=sb_h.set)
        self.tree_logs.grid(row=0, column=0, sticky="nsew")
        sb_v.grid(row=0, column=1, sticky="ns")
        sb_h.grid(row=1, column=0, sticky="ew")

        self._carregar_logs()

    def _carregar_logs(self) -> None:
        """Recarrega a lista de logs."""
        for item in self.tree_logs.get_children():
            self.tree_logs.delete(item)

        logs = db.listar_logs_envio()
        for entry in reversed(logs):  # mais recentes primeiro
            status = str(entry.get("status", ""))
            tag = "ok" if "sucesso" in status.lower() else "erro"
            self.tree_logs.insert("", "end", values=(
                entry.get("data_hora", ""),
                entry.get("destinatario", ""),
                entry.get("mensagem", ""),
                status,
                entry.get("detalhes", ""),
            ), tags=(tag,))

        self.tree_logs.tag_configure("ok", foreground=self.cores["sucesso"])
        self.tree_logs.tag_configure("erro", foreground=self.cores["erro"])

    def _limpar_logs(self) -> None:
        """Limpa todos os logs após confirmação do usuário."""
        if messagebox.askyesno("Confirmar Limpeza", "Deseja limpar todos os logs? Esta ação não pode ser desfeita."):
            if db.limpar_logs():
                messagebox.showinfo("FraterLink", "Logs limpos com sucesso.")
                self._carregar_logs()
            else:
                messagebox.showerror("FraterLink", "Erro ao limpar logs.")

    def _exportar_logs(self) -> None:
        """Exporta logs para arquivo CSV escolhido pelo usuário."""
        caminho = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            title="Exportar logs"
        )
        if caminho:
            if db.exportar_logs_csv(caminho):
                messagebox.showinfo("FraterLink", f"Logs exportados para:\n{caminho}")
            else:
                messagebox.showerror("FraterLink", "Erro ao exportar logs.")