# ui/main_window/aba_parentes.py
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
from datetime import datetime

import database.excel_handler as db
from ui.centralize_utils import centralizar_em_relacao_a
from ui.main_window_sub_screen.base_aba import BaseAba

# tkcalendar é opcional
try:
    from tkcalendar import DateEntry
    TKCALENDAR_DISPONIVEL = True
except ImportError:
    TKCALENDAR_DISPONIVEL = False


class AbaParentes(BaseAba):
    """Aba de gerenciamento de parentes"""
    
    def __init__(self, parent, cores, fontes):
        super().__init__(parent, cores, fontes)
        self._construir()
    
    def _construir(self):
        """Constrói toda a interface da aba parentes"""
        frame = self  # self já é o Frame (herda de BaseAba)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        # Barra de ferramentas
        toolbar = ttk.Frame(frame)
        toolbar.grid(row=0, column=0, padx=12, pady=(12, 4), sticky="ew")

        ttk.Label(toolbar, text="Parentes", style="Title.TLabel").pack(side=tk.LEFT)

        ttk.Button(toolbar, text="➕ Adicionar", style="Primary.TButton",
                   command=self._abrir_form_parente).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="✏️ Editar", style="Neutral.TButton",
                   command=self._editar_parente_selecionado).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="🗑️ Excluir", style="Danger.TButton",
                   command=self._excluir_parente_selecionado).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="🔄 Atualizar", style="Neutral.TButton",
                   command=self._carregar_parentes).pack(side=tk.RIGHT, padx=4)

        # Filtro
        frame_filtro = ttk.Frame(frame)
        frame_filtro.grid(row=1, column=0, padx=12, pady=2, sticky="ew")
        ttk.Label(frame_filtro, text="Filtrar:").pack(side=tk.LEFT)
        self.entry_filtro_parente = ttk.Entry(frame_filtro, width=30)
        self.entry_filtro_parente.pack(side=tk.LEFT, padx=6)
        self.entry_filtro_parente.bind("<KeyRelease>", lambda e: self._carregar_parentes())
        ttk.Button(frame_filtro, text="✖ Limpar", style="Neutral.TButton",
                   command=self._limpar_filtro_parente).pack(side=tk.LEFT)

        # Treeview de parentes
        frame_tree = ttk.Frame(frame)
        frame_tree.grid(row=2, column=0, padx=12, pady=8, sticky="nsew")
        frame.rowconfigure(2, weight=1)
        frame_tree.columnconfigure(0, weight=1)
        frame_tree.rowconfigure(0, weight=1)

        cols = ("id", "nome", "parentesco", "sexo", "nascimento", "membro", "ativo")
        self.tree_parentes = ttk.Treeview(frame_tree, columns=cols, show="headings")
        self.tree_parentes.heading("id", text="ID")
        self.tree_parentes.heading("nome", text="Nome Completo")
        self.tree_parentes.heading("parentesco", text="Parentesco")
        self.tree_parentes.heading("sexo", text="Sexo")
        self.tree_parentes.heading("nascimento", text="Nascimento")
        self.tree_parentes.heading("membro", text="Membro Vinculado")
        self.tree_parentes.heading("ativo", text="Ativo")
        self.tree_parentes.column("id", width=40, anchor="center")
        self.tree_parentes.column("nome", width=200)
        self.tree_parentes.column("parentesco", width=100, anchor="center")
        self.tree_parentes.column("sexo", width=50, anchor="center")
        self.tree_parentes.column("nascimento", width=90, anchor="center")
        self.tree_parentes.column("membro", width=200)
        self.tree_parentes.column("ativo", width=60, anchor="center")

        sb = ttk.Scrollbar(frame_tree, orient="vertical", command=self.tree_parentes.yview)
        self.tree_parentes.configure(yscrollcommand=sb.set)
        self.tree_parentes.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        self.tree_parentes.bind("<Double-1>", lambda e: self._editar_parente_selecionado())

        self._carregar_parentes()

    def _limpar_filtro_parente(self) -> None:
        self.entry_filtro_parente.delete(0, tk.END)
        self._carregar_parentes()

    def _carregar_parentes(self) -> None:
        """Recarrega a lista de parentes com filtro."""
        for item in self.tree_parentes.get_children():
            self.tree_parentes.delete(item)

        filtro = self.entry_filtro_parente.get().lower()
        parentes = db.listar_parentes()

        for p in parentes:
            nome = str(p.get("nome_completo", "")).lower()
            if filtro and filtro not in nome:
                continue
            membro = db.obter_membro(str(p.get("id_membro", "")))
            nome_membro = membro.get("nome_completo", "?") if membro else "?"
            ativo = "✅" if str(p.get("ativo", "")).lower() == "true" else "❌"
            self.tree_parentes.insert("", "end", iid=str(p.get("id")), values=(
                p.get("id", ""),
                p.get("nome_completo", ""),
                p.get("tipo_parentesco", ""),
                p.get("sexo", ""),
                p.get("data_nascimento", ""),
                nome_membro,
                ativo
            ))

    def _obter_parente_selecionado(self) -> Optional[dict]:
        sel = self.tree_parentes.selection()
        if not sel:
            messagebox.showwarning("FraterLink", "Selecione um parente na lista.")
            return None
        parentes = db.listar_parentes()
        for p in parentes:
            if str(p.get("id")) == str(sel[0]):
                return p
        return None

    def _abrir_form_parente(self, parente: Optional[dict] = None) -> None:
        """Abre formulário de parente."""
        membros = db.listar_membros(apenas_ativos=True)
        if not membros:
            messagebox.showwarning("FraterLink", "Cadastre ao menos um membro antes de adicionar parentes.")
            return
        # parent = self.winfo_toplevel() pega a janela principal
        FormParente(self.winfo_toplevel(), self.cores, self.fontes, 
                    parente, membros, callback=self._carregar_parentes)

    def _editar_parente_selecionado(self) -> None:
        parente = self._obter_parente_selecionado()
        if parente:
            self._abrir_form_parente(parente)

    def _excluir_parente_selecionado(self) -> None:
        parente = self._obter_parente_selecionado()
        if not parente:
            return
        nome = parente.get("nome_completo", "")
        if messagebox.askyesno("Confirmar Exclusão", f"Deseja excluir o parente '{nome}'?"):
            if db.excluir_parente(str(parente["id"])):
                messagebox.showinfo("FraterLink", "Parente excluído.")
                self._carregar_parentes()
            else:
                messagebox.showerror("FraterLink", "Erro ao excluir parente.")


# ---------------------------------------------------------------------------
# Formulário de Parente
# ---------------------------------------------------------------------------
class FormParente(tk.Toplevel):
    """
    Janela modal para adicionar ou editar um parente.
    Melhorias v2: Combobox para sexo (fix bug F), DateEntry, campos maiores,
    área de mensagem maior com scrollbar, botões de marcadores.
    """

    TIPOS_PARENTESCO = ["Filhos", "Esposa", "Irmao"]#, "Pai", "Mãe"]
    OPCOES_SEXO = ["M — Masculino", "F — Feminino"]

    def __init__(self, parent, cores: dict, fontes: dict,
                 parente: Optional[dict], membros: list[dict], callback) -> None:
        super().__init__(parent)
        self.cores = cores
        self.fontes = fontes
        self.parente = parente
        self.membros = membros
        self.callback = callback

        titulo = f"Editar Parente — {parente['nome_completo']}" if parente else "Novo Parente"
        self.title(titulo)
        
        # 🔧 ESCONDE a janela enquanto constrói
        self.withdraw()
            
        largura = 580
        altura = 640
        self.geometry(f"{largura}x{altura}")
        self.minsize(520, 580)
        self.configure(bg=cores["bg_principal"])  
        self.grab_set()
        self.resizable(True, True)
        self._construir()
        
        # Força cálculo do tamanho real
        self.update_idletasks()
        # Centraliza em relação à janela pai
        centralizar_em_relacao_a(self, parent)          
        # 🔧 MOSTRA a janela já na posição correta
        self.deiconify()

    def _construir(self) -> None:
        c = self.cores
        f = self.fontes
        pad = {"padx": 14, "pady": 5}

        frame = tk.Frame(self, bg=c["bg_principal"])
        frame.pack(fill=tk.BOTH, expand=True, padx=18, pady=14)
        frame.columnconfigure(1, weight=1)

        def lbl(texto: str, row: int, rowspan: int = 1) -> None:
            tk.Label(frame, text=texto, bg=c["bg_principal"],
                     fg=c["fg_label"], font=f["normal"],
                     justify=tk.LEFT, anchor="nw").grid(
                row=row, column=0, rowspan=rowspan, sticky="nw", **pad)

        p = self.parente or {}

        # --- Nome Completo ---
        lbl("Nome Completo:", 0)
        self.entry_nome = ttk.Entry(frame, width=44)
        self.entry_nome.insert(0, p.get("nome_completo", ""))
        self.entry_nome.grid(row=0, column=1, sticky="ew", **pad)

        # --- Tipo de Parentesco ---
        lbl("Tipo de Parentesco:", 1)
        self.var_tipo = tk.StringVar(value=p.get("tipo_parentesco", "Filhos"))
        combo_tipo = ttk.Combobox(
            frame, textvariable=self.var_tipo,
            values=self.TIPOS_PARENTESCO, state="readonly", width=22
        )
        combo_tipo.grid(row=1, column=1, sticky="w", **pad)

        # --- Sexo: Combobox (fix bug F não salvar) ---
        lbl("Sexo:", 2)
        sexo_atual = p.get("sexo", "M").upper().strip()
        opcao_inicial = next(
            (op for op in self.OPCOES_SEXO if op.startswith(sexo_atual)),
            self.OPCOES_SEXO[0]
        )
        self.var_sexo = tk.StringVar(value=opcao_inicial)
        combo_sexo = ttk.Combobox(
            frame, textvariable=self.var_sexo,
            values=self.OPCOES_SEXO, state="readonly", width=22
        )
        combo_sexo.grid(row=2, column=1, sticky="w", **pad)

        # --- Data de Nascimento ---
        lbl("Data Nascimento:", 3)
        nasc_valor = p.get("data_nascimento", "").strip()

        if TKCALENDAR_DISPONIVEL:
            data_inicial = None
            for fmt in ("%d/%m/%Y", "%d/%m"):
                try:
                    parsed = datetime.strptime(nasc_valor, fmt)
                    data_inicial = parsed.replace(
                        year=parsed.year if fmt == "%d/%m/%Y" else datetime.today().year
                    )
                    break
                except ValueError:
                    continue

            self.date_nasc = DateEntry(
                frame,
                width=20,
                date_pattern="dd/mm/yyyy",
                background=c["bg_input"],
                foreground=c["fg_texto"],
                borderwidth=1,
                selectbackground=c["destaque"],
                selectforeground=c["btn_fg"],
                normalbackground=c["bg_secundario"],
                normalforeground=c["fg_texto"],
                othermonthbackground=c["bg_header"],
                othermonthforeground=c["fg_subtexto"],
                weekendforeground=c["aviso"],
                headersbackground=c["bg_header"],
                headersforeground=c["destaque"],
            )
            if data_inicial:
                self.date_nasc.set_date(data_inicial)
            self.date_nasc.grid(row=3, column=1, sticky="w", **pad)
            self._usa_datepicker = True
        else:
            frame_nasc = tk.Frame(frame, bg=c["bg_principal"])
            frame_nasc.grid(row=3, column=1, sticky="w", **pad)
            self.entry_nasc = ttk.Entry(frame_nasc, width=18)
            self.entry_nasc.insert(0, nasc_valor)
            self.entry_nasc.pack(side=tk.LEFT)
            tk.Label(frame_nasc, text="  DD/MM ou DD/MM/AAAA",
                     bg=c["bg_principal"], fg=c["fg_subtexto"],
                     font=f["pequeno"]).pack(side=tk.LEFT)
            self._usa_datepicker = False

        # --- Membro Vinculado ---
        lbl("Membro Vinculado:", 4)
        nomes_membros = [f"{m['id']} - {m['nome_completo']}" for m in self.membros]
        self.var_membro = tk.StringVar()
        if p.get("id_membro"):
            for m in self.membros:
                if str(m["id"]) == str(p["id_membro"]):
                    self.var_membro.set(f"{m['id']} - {m['nome_completo']}")
                    break
        combo_membro = ttk.Combobox(
            frame, textvariable=self.var_membro,
            values=nomes_membros, state="readonly", width=42
        )
        combo_membro.grid(row=4, column=1, sticky="ew", **pad)

        # --- Ativo ---
        lbl("Ativo:", 5)
        self.var_ativo = tk.BooleanVar(value=str(p.get("ativo", "true")).lower() == "true")
        ttk.Checkbutton(frame, variable=self.var_ativo).grid(row=5, column=1, sticky="w", **pad)

        # --- Mensagem Personalizada (maior + scrollbar) ---
        lbl("Mensagem\nPersonalizada\n(opcional):", 6, rowspan=2)

        frame_msg = tk.Frame(frame, bg=c["bg_principal"])
        frame_msg.grid(row=6, column=1, sticky="nsew", **pad)
        frame_msg.columnconfigure(0, weight=1)
        frame.rowconfigure(6, weight=1)

        self.text_msg = tk.Text(
            frame_msg, height=8, width=44,
            bg=c["bg_input"], fg=c["fg_texto"],
            font=f["pequeno"], insertbackground=c["fg_texto"],
            wrap=tk.WORD, relief=tk.FLAT, borderwidth=1,
            highlightthickness=1, highlightbackground=c["borda"]
        )
        sb_msg = ttk.Scrollbar(frame_msg, orient="vertical", command=self.text_msg.yview)
        self.text_msg.configure(yscrollcommand=sb_msg.set)
        self.text_msg.grid(row=0, column=0, sticky="nsew")
        sb_msg.grid(row=0, column=1, sticky="ns")

        if p.get("id"):
            msg_custom = db.obter_mensagem_personalizada("parente", str(p["id"]))
            if msg_custom:
                self.text_msg.insert("1.0", msg_custom)

        # --- Botões de marcadores ---
        self._construir_botoes_marcadores(frame, self.text_msg, row=7)

        # --- Botões de ação ---
        btn_frame = tk.Frame(frame, bg=c["bg_principal"])
        btn_frame.grid(row=8, column=0, columnspan=2, pady=10)

        ttk.Button(btn_frame, text="💾 Salvar",
                   style="Primary.TButton",
                   command=self._salvar).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Cancelar",
                   style="Neutral.TButton",
                   command=self.destroy).pack(side=tk.LEFT, padx=6)

    def _construir_botoes_marcadores(self, parent_frame: tk.Frame,
                                     text_widget: tk.Text, row: int) -> None:
        """
        Faixa de botões que inserem marcadores no Text widget.
        Usa grid com quebra automática de linha para não estourar a janela.
        """
        c = self.cores
        f = self.fontes

        marcadores = [
            ("[NOME]",       "[NOME_DESTINATARIO]"),
            ("[TRATAMENTO]", "[TRATAMENTO]"),
            ("[LOJA]",       "[NOME_DA_LOJA]"),
            ("[IR.MEMBRO]",  "[TRATAMENTO_MEMBRO]"),
            ("[NM.MEMBRO]",  "[NOME_MEMBRO]"),
            ("[CARGO]",      "[CARGO_MEMBRO]"),
            ("[MATCHCODE]",  "[MATCHCODE_CARGO]"),
        ]

        container = tk.Frame(parent_frame, bg=c["bg_principal"])
        container.grid(row=row, column=1, sticky="ew", padx=14, pady=(2, 6))

        tk.Label(
            container,
            text="↩ Marcadores:",
            bg=c["bg_principal"],
            fg=c["fg_subtexto"],
            font=f["pequeno"],
        ).grid(row=0, column=0, columnspan=8, sticky="w", pady=(0, 3))

        MAX_POR_LINHA = 4

        for i, (label_btn, marcador) in enumerate(marcadores):
            linha = 1 + (i // MAX_POR_LINHA)
            coluna = i % MAX_POR_LINHA

            def _inserir(m=marcador):
                text_widget.insert(tk.INSERT, m)
                text_widget.focus_set()

            tk.Button(
                container,
                text=label_btn,
                command=_inserir,
                bg=c["btn_neutral_bg"],
                fg=c["btn_neutral_fg"],
                font=(f["pequeno"][0], 8),
                relief=tk.FLAT,
                padx=6, pady=2,
                cursor="hand2",
                activebackground=c["destaque"],
                activeforeground=c["btn_fg"],
            ).grid(row=linha, column=coluna, padx=2, pady=1, sticky="ew")

        for col in range(MAX_POR_LINHA):
            container.columnconfigure(col, weight=1)

    def _obter_sexo(self) -> str:
        valor = self.var_sexo.get()
        return valor[0].upper() if valor else "M"

    def _obter_data_nascimento(self) -> str:
        if self._usa_datepicker:
            try:
                d = self.date_nasc.get_date()
                return d.strftime("%d/%m/%Y")
            except Exception:
                return self.date_nasc.get()
        else:
            return self.entry_nasc.get().strip()

    def _salvar(self) -> None:
        nome = self.entry_nome.get().strip()
        nasc = self._obter_data_nascimento()
        sel_membro = self.var_membro.get()

        if not nome:
            messagebox.showwarning("FraterLink", "Nome é obrigatório.", parent=self)
            return

        if not sel_membro:
            messagebox.showwarning("FraterLink", "Selecione o membro vinculado.", parent=self)
            return

        if nasc and not db.validar_data_nascimento(nasc):
            messagebox.showerror(
                "FraterLink",
                "Data de nascimento inválida.\nUse DD/MM ou DD/MM/AAAA.",
                parent=self
            )
            return

        sexo = self._obter_sexo()
        id_membro = sel_membro.split(" - ")[0].strip()

        dados = {
            "nome_completo": nome,
            "tipo_parentesco": self.var_tipo.get(),
            "sexo": sexo,
            "data_nascimento": nasc,
            "id_membro": id_membro,
            "ativo": str(self.var_ativo.get()).lower(),
        }

        if self.parente:
            sucesso = db.editar_parente(str(self.parente["id"]), dados)
            id_alvo = str(self.parente["id"])
        else:
            sucesso = db.adicionar_parente(dados)
            parentes = db.listar_parentes()
            id_alvo = str(parentes[-1]["id"]) if parentes else "1"

        msg_custom = self.text_msg.get("1.0", tk.END).strip()
        if msg_custom:
            db.salvar_mensagem_personalizada("parente", id_alvo, msg_custom)

        if sucesso:
            self.callback()
            self.destroy()
        else:
            messagebox.showerror("FraterLink", "Erro ao salvar parente.", parent=self)