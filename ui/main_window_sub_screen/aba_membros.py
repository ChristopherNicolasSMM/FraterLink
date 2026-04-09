# ui/main_window/aba_membros.py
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


class AbaMembros(BaseAba):
    def __init__(self, parent, cores, fontes):
        super().__init__(parent, cores, fontes)
        self._construir()
    
    def _construir(self):
        """Constrói toda a interface da aba membros"""
        frame = self  # self já é o Frame (herda de BaseAba)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(2, weight=1)

        # Barra de ferramentas
        toolbar = ttk.Frame(frame)
        toolbar.grid(row=0, column=0, padx=12, pady=(12, 4), sticky="ew")

        ttk.Label(toolbar, text="Membros", style="Title.TLabel").pack(side=tk.LEFT)

        ttk.Button(toolbar, text="➕ Adicionar", style="Primary.TButton",
                   command=self._abrir_form_membro).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="✏️ Editar", style="Neutral.TButton",
                   command=self._editar_membro_selecionado).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="🗑️ Excluir", style="Danger.TButton",
                   command=self._excluir_membro_selecionado).pack(side=tk.RIGHT, padx=4)
        ttk.Button(toolbar, text="🔄 Atualizar", style="Neutral.TButton",
                   command=self._carregar_membros).pack(side=tk.RIGHT, padx=4)

        # Filtro
        frame_filtro = ttk.Frame(frame)
        frame_filtro.grid(row=1, column=0, padx=12, pady=2, sticky="ew")
        ttk.Label(frame_filtro, text="Filtrar:").pack(side=tk.LEFT)
        self.entry_filtro_membro = ttk.Entry(frame_filtro, width=30)
        self.entry_filtro_membro.pack(side=tk.LEFT, padx=6)
        self.entry_filtro_membro.bind("<KeyRelease>", lambda e: self._carregar_membros())
        ttk.Button(frame_filtro, text="✖ Limpar", style="Neutral.TButton",
                   command=self._limpar_filtro_membro).pack(side=tk.LEFT)

        # Treeview de membros
        frame_tree = ttk.Frame(frame)
        frame_tree.grid(row=2, column=0, padx=12, pady=8, sticky="nsew")
        frame.rowconfigure(2, weight=1)
        frame_tree.columnconfigure(0, weight=1)
        frame_tree.rowconfigure(0, weight=1)

        cols = ("id", "nome", "cargo", "sexo", "nascimento", "telegram", "ativo")
        self.tree_membros = ttk.Treeview(frame_tree, columns=cols, show="headings")
        self.tree_membros.heading("id", text="ID")
        self.tree_membros.heading("nome", text="Nome Completo")
        self.tree_membros.heading("cargo", text="Cargo")
        self.tree_membros.heading("sexo", text="Sexo")
        self.tree_membros.heading("nascimento", text="Nascimento")
        self.tree_membros.heading("telegram", text="Telegram ID")
        self.tree_membros.heading("ativo", text="Ativo")
        self.tree_membros.column("id", width=40, anchor="center")
        self.tree_membros.column("nome", width=220)
        self.tree_membros.column("cargo", width=130)
        self.tree_membros.column("sexo", width=50, anchor="center")
        self.tree_membros.column("nascimento", width=90, anchor="center")
        self.tree_membros.column("telegram", width=120)
        self.tree_membros.column("ativo", width=60, anchor="center")

        sb = ttk.Scrollbar(frame_tree, orient="vertical", command=self.tree_membros.yview)
        self.tree_membros.configure(yscrollcommand=sb.set)
        self.tree_membros.grid(row=0, column=0, sticky="nsew")
        sb.grid(row=0, column=1, sticky="ns")
        self.tree_membros.bind("<Double-1>", lambda e: self._editar_membro_selecionado())

        self._carregar_membros()

    def _limpar_filtro_membro(self) -> None:
        self.entry_filtro_membro.delete(0, tk.END)
        self._carregar_membros()

    def _carregar_membros(self) -> None:
        """Recarrega a lista de membros com filtro aplicado."""
        for item in self.tree_membros.get_children():
            self.tree_membros.delete(item)

        filtro = self.entry_filtro_membro.get().lower()
        membros = db.listar_membros()

        for m in membros:
            nome = str(m.get("nome_completo", "")).lower()
            cargo = str(m.get("cargo", "")).lower()
            if filtro and filtro not in nome and filtro not in cargo:
                continue
            ativo = "✅" if str(m.get("ativo", "")).lower() == "true" else "❌"
            self.tree_membros.insert("", "end", iid=str(m.get("id")), values=(
                m.get("id", ""),
                m.get("nome_completo", ""),
                m.get("cargo", ""),
                m.get("sexo", ""),
                m.get("data_nascimento", ""),
                m.get("telegram_id", ""),
                ativo
            ))

    def _obter_membro_selecionado(self) -> Optional[dict]:
        """Retorna o dicionário do membro selecionado na tree."""
        sel = self.tree_membros.selection()
        if not sel:
            messagebox.showwarning("FraterLink", "Selecione um membro na lista.")
            return None
        return db.obter_membro(sel[0])

    def _abrir_form_membro(self, membro: Optional[dict] = None) -> None:
        """Abre janela de formulário para adicionar ou editar membro."""
        # parent = self.winfo_toplevel() pega a janela principal
        FormMembro(self.winfo_toplevel(), self.cores, self.fontes, 
                   membro, callback=self._carregar_membros)

    def _editar_membro_selecionado(self) -> None:
        membro = self._obter_membro_selecionado()
        if membro:
            self._abrir_form_membro(membro)

    def _excluir_membro_selecionado(self) -> None:
        membro = self._obter_membro_selecionado()
        if not membro:
            return
        nome = membro.get("nome_completo", "")
        if messagebox.askyesno(
            "Confirmar Exclusão",
            f"Deseja excluir o membro '{nome}' e todos os seus parentes?"
        ):
            if db.excluir_membro(str(membro["id"])):
                messagebox.showinfo("FraterLink", "Membro excluído com sucesso.")
                self._carregar_membros()
            else:
                messagebox.showerror("FraterLink", "Erro ao excluir membro.")


# ---------------------------------------------------------------------------
# Formulário de Membro
# ---------------------------------------------------------------------------
class FormMembro(tk.Toplevel):
    """
    Janela modal para adicionar ou editar um membro.
    Melhorias v2: Combobox para sexo (fix bug F), DateEntry para nascimento,
    campos maiores, área de mensagem maior, botões de inserção de marcadores.
    """

    # Opções de sexo exibidas no Combobox — valor real fica antes do espaço
    OPCOES_SEXO = ["M — Masculino", "F — Feminino"]

    def __init__(self, parent, cores: dict, fontes: dict,
                 membro: Optional[dict], callback) -> None:
        super().__init__(parent)
        self.cores = cores
        self.fontes = fontes
        self.membro = membro
        self.callback = callback

        titulo = f"Editar Membro — {membro['nome_completo']}" if membro else "Novo Membro"
        self.title(titulo)
        
        # 🔧 ESCONDE a janela enquanto constrói
        self.withdraw()
        
        largura = 580
        altura = 620
        self.geometry(f"{largura}x{altura}")        
        self.minsize(520, 550)
        self.configure(bg=cores["bg_principal"])
        
        self.grab_set()  # modal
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

        # Frame rolável para acomodar conteúdo em janelas pequenas
        frame = tk.Frame(self, bg=c["bg_principal"])
        frame.pack(fill=tk.BOTH, expand=True, padx=18, pady=14)
        frame.columnconfigure(1, weight=1)

        # ---- Helper: label de campo ----
        def lbl(texto: str, row: int, rowspan: int = 1) -> None:
            tk.Label(frame, text=texto, bg=c["bg_principal"],
                     fg=c["fg_label"], font=f["normal"],
                     justify=tk.LEFT, anchor="nw").grid(
                row=row, column=0, rowspan=rowspan, sticky="nw", **pad)

        m = self.membro or {}

        # --- Nome Completo ---
        lbl("Nome Completo:", 0)
        self.entry_nome = ttk.Entry(frame, width=44)
        self.entry_nome.insert(0, m.get("nome_completo", ""))
        self.entry_nome.grid(row=0, column=1, sticky="ew", **pad)

        # --- Cargo ---
        lbl("Cargo:", 1)
        # Popula com cargos cadastrados se disponível, senão Entry livre
        cargos_lista = db.listar_cargos() if hasattr(db, "listar_cargos") else []
        if cargos_lista:
            nomes_cargos = [f"{cg['nome']} ({cg['matchcode']})" for cg in cargos_lista]
            self.var_cargo = tk.StringVar()
            # Tenta encontrar cargo atual na lista
            cargo_atual = m.get("cargo", "")
            for nc in nomes_cargos:
                if cargo_atual and cargo_atual in nc:
                    self.var_cargo.set(nc)
                    break
            if not self.var_cargo.get():
                self.var_cargo.set(cargo_atual)
            combo_cargo = ttk.Combobox(frame, textvariable=self.var_cargo,
                                       values=nomes_cargos, width=42)
            combo_cargo.grid(row=1, column=1, sticky="ew", **pad)
            self._usa_combo_cargo = True
        else:
            self.entry_cargo = ttk.Entry(frame, width=44)
            self.entry_cargo.insert(0, m.get("cargo", ""))
            self.entry_cargo.grid(row=1, column=1, sticky="ew", **pad)
            self._usa_combo_cargo = False

        # --- Sexo: Combobox em vez de RadioButton (fix do bug F não salvar) ---
        lbl("Sexo:", 2)
        sexo_atual = m.get("sexo", "M").upper().strip()
        # Mapeia o valor armazenado ("M"/"F") para a opção do Combobox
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
        nasc_valor = m.get("data_nascimento", "").strip()

        if TKCALENDAR_DISPONIVEL:
            # Tenta converter DD/MM ou DD/MM/AAAA para o objeto date
            data_inicial = None
            for fmt in ("%d/%m/%Y", "%d/%m"):
                try:
                    parsed = datetime.strptime(nasc_valor, fmt)
                    # Se só tinha DD/MM, usa o ano corrente como placeholder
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
            # Fallback: Entry simples com dica de formato
            frame_nasc = tk.Frame(frame, bg=c["bg_principal"])
            frame_nasc.grid(row=3, column=1, sticky="w", **pad)
            self.entry_nasc = ttk.Entry(frame_nasc, width=18)
            self.entry_nasc.insert(0, nasc_valor)
            self.entry_nasc.pack(side=tk.LEFT)
            tk.Label(frame_nasc, text="  DD/MM ou DD/MM/AAAA",
                     bg=c["bg_principal"], fg=c["fg_subtexto"],
                     font=f["pequeno"]).pack(side=tk.LEFT)
            self._usa_datepicker = False

        # --- Telegram ID ---
        lbl("Telegram ID (opcional):", 4)
        self.entry_telegram = ttk.Entry(frame, width=44)
        self.entry_telegram.insert(0, m.get("telegram_id", ""))
        self.entry_telegram.grid(row=4, column=1, sticky="ew", **pad)

        # --- Ativo ---
        lbl("Ativo:", 5)
        self.var_ativo = tk.BooleanVar(value=str(m.get("ativo", "true")).lower() == "true")
        ttk.Checkbutton(frame, variable=self.var_ativo).grid(row=5, column=1, sticky="w", **pad)

        # --- Mensagem Personalizada (área maior + scrollbar) ---
        lbl("Mensagem\nPersonalizada\n(opcional):", 6, rowspan=2)

        # Container para Text + Scrollbar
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

        if m.get("id"):
            msg_custom = db.obter_mensagem_personalizada("membro", str(m["id"]))
            if msg_custom:
                self.text_msg.insert("1.0", msg_custom)

        # --- Botões de inserção de marcadores ---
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

        # Máximo de botões por linha antes de quebrar
        MAX_POR_LINHA = 4

        for i, (label_btn, marcador) in enumerate(marcadores):
            linha  = 1 + (i // MAX_POR_LINHA)
            coluna = i  % MAX_POR_LINHA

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

        # Distribui colunas igualmente
        for col in range(MAX_POR_LINHA):
            container.columnconfigure(col, weight=1)


    def _construir_botoes_marcadores_old(self, parent_frame: tk.Frame,
                                     text_widget: tk.Text, row: int) -> None:
        """
        Cria uma faixa de botões pequenos que inserem marcadores de template
        na posição atual do cursor no Text widget.
        """
        c = self.cores
        f = self.fontes

        # Marcadores disponíveis: (texto_botao, marcador_inserido)
        marcadores = [
            ("[NOME]",          "[NOME_DESTINATARIO]"),
            ("[TRATAMENTO]",    "[TRATAMENTO]"),
            ("[LOJA]",          "[NOME_DA_LOJA]"),
            ("[IR. MEMBRO]",    "[TRATAMENTO_MEMBRO]"),
            ("[NM MEMBRO]",     "[NOME_MEMBRO]"),
            ("[CARGO]",         "[CARGO_MEMBRO]"),
            ("[MATCHCODE]",     "[MATCHCODE_CARGO]"),
        ]

        lbl_frame = tk.Frame(parent_frame, bg=c["bg_principal"])
        lbl_frame.grid(row=row, column=1, sticky="we", padx=14, pady=(0, 4))

        tk.Label(lbl_frame, text="Inserir marcador:",
                 bg=c["bg_principal"], fg=c["fg_subtexto"],
                 font=f["pequeno"]).pack(side=tk.LEFT, pady=(0, 2))

        btn_frame = tk.Frame(parent_frame, bg=c["bg_principal"])
        btn_frame.grid(row=row + 1 if row == 7 else row, column=1,
                       sticky="w", padx=14, pady=(0, 4))
        # Reorganiza para ficar na mesma linha da label
        lbl_frame.grid_forget()
        btn_frame.grid_forget()

        # Um único frame que engloba label + botões
        container = tk.Frame(parent_frame, bg=c["bg_principal"])
        container.grid(row=row, column=1, sticky="we", padx=14, pady=(2, 6))

        tk.Label(container, text="↩ Marcadores:",
                 bg=c["bg_principal"], fg=c["fg_subtexto"],
                 font=f["pequeno"]).pack(side=tk.LEFT, padx=(0, 6))

        for label_btn, marcador in marcadores:
            # Closure explícita para capturar marcador corretamente no loop
            def _inserir(m=marcador):
                text_widget.insert(tk.INSERT, m)
                text_widget.focus_set()

            btn = tk.Button(
                container,
                text=label_btn,
                command=_inserir,
                bg=c["btn_neutral_bg"],
                fg=c["btn_neutral_fg"],
                font=(f["pequeno"][0], 8),
                relief=tk.FLAT,
                padx=5, pady=2,
                cursor="hand2",
                activebackground=c["destaque"],
                activeforeground=c["btn_fg"],
            )
            btn.pack(side=tk.LEFT, padx=2)

    def _obter_sexo(self) -> str:
        """Extrai o código 'M' ou 'F' do valor selecionado no Combobox."""
        valor = self.var_sexo.get()
        return valor[0].upper() if valor else "M"

    def _obter_data_nascimento(self) -> str:
        """Retorna a data de nascimento no formato DD/MM/YYYY."""
        if self._usa_datepicker:
            try:
                # DateEntry.get_date() retorna datetime.date
                d = self.date_nasc.get_date()
                return d.strftime("%d/%m/%Y")
            except Exception:
                return self.date_nasc.get()
        else:
            return self.entry_nasc.get().strip()

    def _obter_cargo(self) -> str:
        """Retorna o cargo selecionado."""
        if self._usa_combo_cargo:
            valor = self.var_cargo.get().strip()
            # Remove o matchcode entre parênteses se presente
            if " (" in valor:
                return valor.split(" (")[0].strip()
            return valor
        else:
            return self.entry_cargo.get().strip()

    def _salvar(self) -> None:
        nome = self.entry_nome.get().strip()
        nasc = self._obter_data_nascimento()

        if not nome:
            messagebox.showwarning("FraterLink", "Nome é obrigatório.", parent=self)
            return

        if nasc and not db.validar_data_nascimento(nasc):
            messagebox.showerror(
                "FraterLink",
                "Data de nascimento inválida.\nUse DD/MM ou DD/MM/AAAA.",
                parent=self
            )
            return

        # Extrai sexo corretamente do Combobox (fix bug principal)
        sexo = self._obter_sexo()

        dados = {
            "nome_completo": nome,
            "cargo": self._obter_cargo(),
            "sexo": sexo,
            "telegram_id": self.entry_telegram.get().strip(),
            "data_nascimento": nasc,
            "ativo": str(self.var_ativo.get()).lower(),
        }

        if self.membro:
            sucesso = db.editar_membro(str(self.membro["id"]), dados)
            id_alvo = str(self.membro["id"])
        else:
            sucesso = db.adicionar_membro(dados)
            membros = db.listar_membros()
            id_alvo = str(membros[-1]["id"]) if membros else "1"

        # Salva mensagem personalizada se preenchida
        msg_custom = self.text_msg.get("1.0", tk.END).strip()
        if msg_custom:
            db.salvar_mensagem_personalizada("membro", id_alvo, msg_custom)

        if sucesso:
            self.callback()
            self.destroy()
        else:
            messagebox.showerror("FraterLink", "Erro ao salvar membro.", parent=self)
