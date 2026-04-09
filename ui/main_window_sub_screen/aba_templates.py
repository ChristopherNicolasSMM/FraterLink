# ui/main_window/aba_templates.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional

import database.excel_handler as db
from ui.main_window_sub_screen.base_aba import BaseAba


class AbaTemplates(BaseAba):
    """Aba de editor visual de templates de mensagem"""
    
    def __init__(self, parent, cores, fontes):
        super().__init__(parent, cores, fontes)
        self._tpl_id_editando: Optional[str] = None
        self._templates_cache = []
        self._construir()
    
    def _construir(self):
        """
        Aba de editor visual de templates de mensagem.
        Layout: lista à esquerda | editor + preview à direita.
        Suporta import/export JSON para compartilhar templates entre lojas.
        """
        frame = self  # self já é o Frame (herda de BaseAba)
        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(1, weight=1)

        # ── Toolbar superior ───────────────────────────────────────────────
        tb = ttk.Frame(frame)
        tb.grid(row=0, column=0, columnspan=2, padx=12, pady=(12, 4), sticky="ew")

        ttk.Label(tb, text="Templates de Mensagem", style="Title.TLabel").pack(side=tk.LEFT)

        ttk.Button(tb, text="⬆ Exportar JSON", style="Neutral.TButton",
                   command=self._exportar_templates).pack(side=tk.RIGHT, padx=3)
        ttk.Button(tb, text="⬇ Importar JSON", style="Neutral.TButton",
                   command=self._importar_templates).pack(side=tk.RIGHT, padx=3)
        ttk.Button(tb, text="↺ Restaurar Padrões", style="Neutral.TButton",
                   command=self._restaurar_templates_padrao).pack(side=tk.RIGHT, padx=3)

        # ── Painel esquerdo: lista de templates ────────────────────────────
        frame_lista = ttk.LabelFrame(frame, text=" Templates Cadastrados ")
        frame_lista.grid(row=1, column=0, padx=(12, 4), pady=4, sticky="nsew")
        frame_lista.rowconfigure(0, weight=1)
        frame_lista.columnconfigure(0, weight=1)
        frame.columnconfigure(0, minsize=220)

        self.lb_templates = tk.Listbox(
            frame_lista,
            bg=self.cores["bg_input"],
            fg=self.cores["fg_texto"],
            selectbackground=self.cores["destaque"],
            selectforeground=self.cores["btn_fg"],
            font=self.fontes["normal"],
            relief=tk.FLAT,
            borderwidth=0,
            activestyle="none",
        )
        sb_lb = ttk.Scrollbar(frame_lista, orient="vertical",
                              command=self.lb_templates.yview)
        self.lb_templates.configure(yscrollcommand=sb_lb.set)
        self.lb_templates.grid(row=0, column=0, sticky="nsew", padx=(4, 0), pady=4)
        sb_lb.grid(row=0, column=1, sticky="ns", pady=4)
        self.lb_templates.bind("<<ListboxSelect>>", self._ao_selecionar_template)

        # Botões de lista
        btn_lista = ttk.Frame(frame_lista)
        btn_lista.grid(row=1, column=0, columnspan=2, pady=(0, 6), padx=4)
        ttk.Button(btn_lista, text="➕ Novo", style="Primary.TButton",
                   command=self._novo_template).pack(side=tk.LEFT, padx=3)
        ttk.Button(btn_lista, text="🗑 Excluir", style="Danger.TButton",
                   command=self._excluir_template).pack(side=tk.LEFT, padx=3)

        # ── Painel direito: editor ─────────────────────────────────────────
        frame_editor = ttk.LabelFrame(frame, text=" Editor ")
        frame_editor.grid(row=1, column=1, padx=(4, 12), pady=4, sticky="nsew")
        frame_editor.columnconfigure(1, weight=1)
        frame_editor.rowconfigure(3, weight=1)
        frame_editor.rowconfigure(6, weight=1)

        c = self.cores
        f = self.fontes
        pad = {"padx": 10, "pady": 4}

        # Nome do template
        ttk.Label(frame_editor, text="Nome:").grid(row=0, column=0, sticky="w", **pad)
        self.entry_tpl_nome = ttk.Entry(frame_editor, width=40)
        self.entry_tpl_nome.grid(row=0, column=1, sticky="ew", **pad)

        # Linha 1 do editor: Ativo + Ordem + Sexo Alvo + Tipo Alvo
        frame_meta = ttk.Frame(frame_editor)
        frame_meta.grid(row=1, column=0, columnspan=2, sticky="w", padx=10, pady=2)

        self.var_tpl_ativo = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame_meta, text="Ativo",
                        variable=self.var_tpl_ativo).pack(side=tk.LEFT)

        ttk.Label(frame_meta, text="  Ordem:").pack(side=tk.LEFT)
        self.entry_tpl_ordem = ttk.Entry(frame_meta, width=4)
        self.entry_tpl_ordem.pack(side=tk.LEFT, padx=(4, 12))

        ttk.Label(frame_meta, text="Sexo alvo:").pack(side=tk.LEFT)
        self.var_tpl_sexo = tk.StringVar(value="")
        combo_sexo_tpl = ttk.Combobox(
            frame_meta,
            textvariable=self.var_tpl_sexo,
            values=["", "M — Masculino", "F — Feminino"],
            state="readonly",
            width=14,
        )
        combo_sexo_tpl.pack(side=tk.LEFT, padx=(4, 12))
        combo_sexo_tpl.bind("<<ComboboxSelected>>",
                            lambda e: self._atualizar_preview_template())

        ttk.Label(frame_meta, text="Tipo alvo:").pack(side=tk.LEFT)
        self.var_tpl_tipo = tk.StringVar(value="")
        combo_tipo_tpl = ttk.Combobox(
            frame_meta,
            textvariable=self.var_tpl_tipo,
            values=["", "membro", "parente"],
            state="readonly",
            width=10,
        )
        combo_tipo_tpl.pack(side=tk.LEFT, padx=4)
        combo_tipo_tpl.bind("<<ComboboxSelected>>",
                            lambda e: self._atualizar_preview_template())

        ttk.Label(frame_meta,
                  text="  (vazio = genérico)",
                  foreground=self.cores["fg_subtexto"],
                  ).pack(side=tk.LEFT, padx=(4, 0))

        # Texto do template
        ttk.Label(frame_editor, text="Texto:").grid(row=2, column=0, sticky="nw", **pad)

        frame_txt = ttk.Frame(frame_editor)
        frame_txt.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=10, pady=2)
        frame_txt.columnconfigure(0, weight=1)
        frame_txt.rowconfigure(0, weight=1)

        self.text_tpl = tk.Text(
            frame_txt, height=7, wrap=tk.WORD,
            bg=c["bg_input"], fg=c["fg_texto"],
            font=f["normal"], insertbackground=c["fg_texto"],
            relief=tk.FLAT, borderwidth=0,
            highlightthickness=1, highlightbackground=c["borda"],
        )
        sb_txt = ttk.Scrollbar(frame_txt, orient="vertical", command=self.text_tpl.yview)
        self.text_tpl.configure(yscrollcommand=sb_txt.set)
        self.text_tpl.grid(row=0, column=0, sticky="nsew")
        sb_txt.grid(row=0, column=1, sticky="ns")
        self.text_tpl.bind("<KeyRelease>", lambda e: self._atualizar_preview_template())

        # Botões de marcadores
        frame_marc = tk.Frame(frame_editor, bg=c["bg_principal"])
        frame_marc.grid(row=4, column=0, columnspan=2, sticky="w", padx=10, pady=(2, 4))
        tk.Label(frame_marc, text="↩ Inserir:",
                 bg=c["bg_principal"], fg=c["fg_subtexto"],
                 font=f["pequeno"]).pack(side=tk.LEFT, padx=(0, 4))
        for label_btn, marcador in [
            ("[NOME]",       "[NOME_DESTINATARIO]"),
            ("[TRATAMENTO]", "[TRATAMENTO]"),
            ("[LOJA]",       "[NOME_DA_LOJA]"),
            ("[IR.MEMBRO]",  "[TRATAMENTO_MEMBRO]"),
            ("[NM.MEMBRO]",  "[NOME_MEMBRO]"),
            ("[CARGO]",      "[CARGO_MEMBRO]"),
            ("[MATCH]",      "[MATCHCODE_CARGO]"),
        ]:
            def _ins(m=marcador):
                self.text_tpl.insert(tk.INSERT, m)
                self.text_tpl.focus_set()
                self._atualizar_preview_template()
            tk.Button(
                frame_marc, text=label_btn, command=_ins,
                bg=c["btn_neutral_bg"], fg=c["btn_neutral_fg"],
                font=(f["pequeno"][0], 8), relief=tk.FLAT,
                padx=4, pady=1, cursor="hand2",
                activebackground=c["destaque"], activeforeground=c["btn_fg"],
            ).pack(side=tk.LEFT, padx=2)

        # Botão salvar template
        frame_save = ttk.Frame(frame_editor)
        frame_save.grid(row=5, column=0, columnspan=2, sticky="w", padx=10, pady=4)
        ttk.Button(frame_save, text="💾 Salvar Template", style="Primary.TButton",
                   command=self._salvar_template).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Label(frame_save, text="← selecione na lista ou crie novo",
                  style="TLabel").pack(side=tk.LEFT)

        # Preview
        ttk.Label(frame_editor, text="Preview (valores fictícios):").grid(
            row=6, column=0, sticky="nw", **pad)

        frame_prev = ttk.Frame(frame_editor)
        frame_prev.grid(row=6, column=1, sticky="nsew", padx=10, pady=4)
        frame_prev.columnconfigure(0, weight=1)
        frame_prev.rowconfigure(0, weight=1)

        self.text_preview = tk.Text(
            frame_prev, height=5, wrap=tk.WORD, state=tk.DISABLED,
            bg=c["bg_header"], fg=c["fg_subtexto"],
            font=f["pequeno"], relief=tk.FLAT, borderwidth=0,
            highlightthickness=1, highlightbackground=c["borda"],
        )
        self.text_preview.grid(row=0, column=0, sticky="nsew")

        # Carrega lista inicial
        self._carregar_lista_templates()

    def _carregar_lista_templates(self) -> None:
        """Recarrega o Listbox com os templates do banco."""
        self.lb_templates.delete(0, tk.END)
        self._templates_cache = db.listar_templates()
        for t in self._templates_cache:
            ativo = "✅" if str(t.get("ativo", "true")).lower() == "true" else "❌"
            sx = str(t.get("sexo_alvo", "") or "").strip().upper()
            ta = str(t.get("tipo_alvo", "") or "").strip()
            badge = ""
            if sx or ta:
                partes = []
                if sx:
                    partes.append(sx)
                if ta:
                    partes.append(ta)
                badge = f" [{'/'.join(partes)}]"
            self.lb_templates.insert(
                tk.END, f"{ativo}{badge} {t.get('nome', '—')}")

    def _ao_selecionar_template(self, _event=None) -> None:
        """Preenche o editor com o template selecionado na lista."""
        sel = self.lb_templates.curselection()
        if not sel:
            return
        idx = sel[0]
        if idx >= len(self._templates_cache):
            return
        t = self._templates_cache[idx]
        self._tpl_id_editando = str(t.get("id", ""))

        self.entry_tpl_nome.delete(0, tk.END)
        self.entry_tpl_nome.insert(0, t.get("nome", ""))

        self.var_tpl_ativo.set(str(t.get("ativo", "true")).lower() == "true")

        self.entry_tpl_ordem.delete(0, tk.END)
        self.entry_tpl_ordem.insert(0, t.get("ordem", ""))

        self.text_tpl.delete("1.0", tk.END)
        self.text_tpl.insert("1.0", t.get("texto", ""))

        sx_raw = str(t.get("sexo_alvo", "") or "").strip().upper()
        if sx_raw == "M":
            self.var_tpl_sexo.set("M — Masculino")
        elif sx_raw == "F":
            self.var_tpl_sexo.set("F — Feminino")
        else:
            self.var_tpl_sexo.set("")

        self.var_tpl_tipo.set(str(t.get("tipo_alvo", "") or "").strip().lower())

        self._atualizar_preview_template()

    def _atualizar_preview_template(self) -> None:
        """Renderiza o preview com valores fictícios adaptados ao sexo/tipo do template."""
        from utils.message_templates import preview_template
        config = db.obter_config()
        nome_loja = config.get("nome_loja", "Loja Exemplo")
        texto_atual = self.text_tpl.get("1.0", tk.END).strip()
        if not texto_atual:
            self.text_preview.configure(state=tk.NORMAL)
            self.text_preview.delete("1.0", tk.END)
            self.text_preview.configure(state=tk.DISABLED)
            return

        sx = self.var_tpl_sexo.get()[:1].upper()
        ta = self.var_tpl_tipo.get().lower().strip()

        prev = preview_template(texto_atual, nome_loja,
                                sexo_alvo=sx, tipo_alvo=ta)

        self.text_preview.configure(state=tk.NORMAL)
        self.text_preview.delete("1.0", tk.END)
        self.text_preview.insert("1.0", prev)
        self.text_preview.configure(state=tk.DISABLED)

    def _novo_template(self) -> None:
        """Limpa o editor para criar um novo template."""
        self._tpl_id_editando = None
        self.lb_templates.selection_clear(0, tk.END)
        self.entry_tpl_nome.delete(0, tk.END)
        self.entry_tpl_nome.insert(0, "Novo Template")
        self.var_tpl_ativo.set(True)
        self.entry_tpl_ordem.delete(0, tk.END)
        self.entry_tpl_ordem.insert(0, "99")
        self.text_tpl.delete("1.0", tk.END)
        self.text_tpl.insert("1.0", "Parabéns, [TRATAMENTO] [NOME_DESTINATARIO]! ")
        self.var_tpl_sexo.set("")
        self.var_tpl_tipo.set("")
        self._atualizar_preview_template()
        self.entry_tpl_nome.focus_set()
        self.entry_tpl_nome.selection_range(0, tk.END)

    def _salvar_template(self) -> None:
        """Salva (cria ou edita) o template atual."""
        nome = self.entry_tpl_nome.get().strip()
        texto = self.text_tpl.get("1.0", tk.END).strip()

        if not nome:
            messagebox.showwarning("FraterLink", "Informe um nome para o template.")
            return
        if not texto:
            messagebox.showwarning("FraterLink", "O texto do template não pode estar vazio.")
            return

        dados = {
            "nome": nome,
            "texto": texto,
            "ativo": str(self.var_tpl_ativo.get()).lower(),
            "ordem": self.entry_tpl_ordem.get().strip() or "99",
            "sexo_alvo": self.var_tpl_sexo.get()[:1].upper(),
            "tipo_alvo": self.var_tpl_tipo.get().lower().strip(),
        }

        if self._tpl_id_editando:
            ok = db.editar_template(self._tpl_id_editando, dados)
            acao = "atualizado"
        else:
            ok = db.adicionar_template(dados)
            acao = "criado"

        if ok:
            self._carregar_lista_templates()
            messagebox.showinfo("FraterLink", f"Template {acao} com sucesso!")
        else:
            messagebox.showerror("FraterLink", "Erro ao salvar template.")

    def _excluir_template(self) -> None:
        """Exclui o template selecionado na lista."""
        if not self._tpl_id_editando:
            messagebox.showwarning("FraterLink", "Selecione um template para excluir.")
            return
        nome = self.entry_tpl_nome.get() or f"ID {self._tpl_id_editando}"
        if not messagebox.askyesno("Confirmar", f"Excluir o template '{nome}'?"):
            return
        ok = db.excluir_template(self._tpl_id_editando)
        if ok:
            self._tpl_id_editando = None
            self._novo_template()
            self._carregar_lista_templates()
        else:
            messagebox.showerror(
                "FraterLink",
                "Não foi possível excluir.\n"
                "Deve existir ao menos 1 template ativo."
            )

    def _exportar_templates(self) -> None:
        """Exporta todos os templates para JSON."""
        caminho = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("Todos", "*.*")],
            initialfile="fraterlink_templates.json",
            title="Exportar Templates",
        )
        if caminho:
            if db.exportar_templates_json(caminho):
                messagebox.showinfo("FraterLink", f"Templates exportados para:\n{caminho}")
            else:
                messagebox.showerror("FraterLink", "Erro ao exportar templates.")

    def _importar_templates(self) -> None:
        """Importa templates de um arquivo JSON."""
        caminho = filedialog.askopenfilename(
            filetypes=[("JSON", "*.json"), ("Todos", "*.*")],
            title="Importar Templates",
        )
        if not caminho:
            return
        resp = messagebox.askyesnocancel(
            "Importar Templates",
            "Deseja SUBSTITUIR todos os templates existentes?\n\n"
            "Sim → substitui tudo\n"
            "Não → adiciona como novos\n"
            "Cancelar → abortar",
        )
        if resp is None:
            return
        ok, msg = db.importar_templates_json(caminho, substituir=resp)
        if ok:
            self._carregar_lista_templates()
            messagebox.showinfo("FraterLink", msg)
        else:
            messagebox.showerror("FraterLink", f"Falha na importação:\n{msg}")

    def _restaurar_templates_padrao(self) -> None:
        """Restaura os 5 templates padrão do sistema."""
        if not messagebox.askyesno(
            "Restaurar Padrões",
            "Isso irá SUBSTITUIR todos os templates pelos 5 padrões do sistema.\n"
            "Templates personalizados serão perdidos.\n\nContinuar?"
        ):
            return
        import json, tempfile, os
        defaults = [
            {"id": "1", "nome": "Formal/Institucional", "ativo": "true", "ordem": "1",
             "texto": ("Hoje o [NOME_DA_LOJA] brilha mais forte para nossa [TRATAMENTO] "
                       "[NOME_DESTINATARIO]. Que sua jornada seja repleta de luz e sabedoria. "
                       "Fraternalmente, família do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]")},
            {"id": "2", "nome": "Alegre/Descontraído",  "ativo": "true", "ordem": "2",
             "texto": ("🎉 Dia de festa! Parabéns para [TRATAMENTO] [NOME_DESTINATARIO]! "
                       "Desejamos saúde, paz e muitos anos de vida. "
                       "Um forte abraço fraternal do [NOME_DA_LOJA]!")},
            {"id": "3", "nome": "Filosófico",           "ativo": "true", "ordem": "3",
             "texto": ("✨ Que a caminhada de [NOME_DESTINATARIO] seja guiada pela luz da verdade. "
                       "Nossas felicitações à família do [TRATAMENTO_MEMBRO] [NOME_MEMBRO].")},
            {"id": "4", "nome": "Curto/Objetivo",       "ativo": "true", "ordem": "4",
             "texto": ("📅 [NOME_DESTINATARIO], hoje é seu dia! "
                       "Nossas felicitações! Ass: [NOME_DA_LOJA]")},
            {"id": "5", "nome": "Poético/Simbólico",    "ativo": "true", "ordem": "5",
             "texto": ("🌅 Que sua vida se renove em alegria. "
                       "Parabéns, [TRATAMENTO] [NOME_DESTINATARIO]! "
                       "Abraço do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]")},
        ]
        tmp = tempfile.mktemp(suffix=".json")
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump({"fraterlink_templates": defaults}, fh, ensure_ascii=False)
        ok, msg = db.importar_templates_json(tmp, substituir=True)
        os.unlink(tmp)
        if ok:
            self._carregar_lista_templates()
            messagebox.showinfo("FraterLink", "Templates padrão restaurados!")
        else:
            messagebox.showerror("FraterLink", f"Erro: {msg}")