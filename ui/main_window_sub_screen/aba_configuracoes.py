# ui/main_window/aba_configuracoes.py
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from typing import Optional

import database.excel_handler as db
from utils.logger import log
from ui.main_window_sub_screen.base_aba import BaseAba


class AbaConfiguracoes(BaseAba):
    """Aba de configurações gerais"""
    
    def __init__(self, parent, cores, fontes, agendador=None, 
                 callback_atualizar_status=None, callback_enviar_agora=None):
        super().__init__(parent, cores, fontes)
        self.agendador = agendador
        self.callback_atualizar_status = callback_atualizar_status
        self.callback_enviar_agora = callback_enviar_agora
        self._construir()
    
    def _construir(self):
        """
        Aba de configurações gerais.
        Inclui: campos Telegram, horário, tema, painel do agendador com countdown
        e teste de disparo em horário específico.
        """
        frame = self  # self já é o Frame (herda de BaseAba)
        frame.columnconfigure(0, weight=1)

        # ── Scrollable interior ────────────────────────────────────────────
        canvas = tk.Canvas(frame, bg=self.cores["bg_principal"],
                           highlightthickness=0)
        scroll = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        frame.rowconfigure(0, weight=1)

        interior = ttk.Frame(canvas)
        interior.columnconfigure(0, weight=1)
        win_id = canvas.create_window((0, 0), window=interior, anchor="nw")

        def _on_resize(e):
            canvas.itemconfig(win_id, width=e.width)
        canvas.bind("<Configure>", _on_resize)
        interior.bind("<Configure>",
                      lambda e: canvas.configure(
                          scrollregion=canvas.bbox("all")))

        config = db.obter_config()

        # ── Seção: Geral ───────────────────────────────────────────────────
        geral = ttk.LabelFrame(interior, text=" Telegram & Loja ")
        geral.grid(row=0, column=0, padx=16, pady=(14, 6), sticky="ew")
        geral.columnconfigure(1, weight=1)

        def _campo(parent, label: str, row: int, valor: str = "",
                   show: str = "") -> ttk.Entry:
            ttk.Label(parent, text=label).grid(
                row=row, column=0, padx=12, pady=5, sticky="w")
            e = ttk.Entry(parent, width=52, show=show)
            e.insert(0, valor)
            e.grid(row=row, column=1, padx=12, pady=5, sticky="ew")
            return e

        self.entry_nome_loja = _campo(geral, "Nome da Loja/Sociedade:", 0,
                                      config.get("nome_loja", ""))
        self.entry_bot_token = _campo(geral, "Telegram Bot Token:", 1,
                                      config.get("telegram_bot_token", ""), show="•")
        
        # Botão para revelar o token
        self.var_mostrar_token = tk.BooleanVar(value=False)
        def _toggle_token():
            self.entry_bot_token.config(
                show="" if self.var_mostrar_token.get() else "•")
        ttk.Checkbutton(geral, text="Mostrar", variable=self.var_mostrar_token,
                        command=_toggle_token).grid(row=1, column=2, padx=4)

        self.entry_group_id = _campo(geral, "Telegram Group/Channel ID:", 2,
                                     config.get("telegram_group_id", ""))

        # ── Seção: Agendador ───────────────────────────────────────────────
        sched_frame = ttk.LabelFrame(interior, text=" Agendador de Envio ")
        sched_frame.grid(row=1, column=0, padx=16, pady=6, sticky="ew")
        sched_frame.columnconfigure(1, weight=1)

        # Horário diário
        ttk.Label(sched_frame, text="Horário diário (HH:MM):").grid(
            row=0, column=0, padx=12, pady=5, sticky="w")
        frame_hr = ttk.Frame(sched_frame)
        frame_hr.grid(row=0, column=1, padx=12, pady=5, sticky="w")
        self.entry_horario = ttk.Entry(frame_hr, width=8)
        self.entry_horario.insert(0, config.get("horario_envio", "08:00"))
        self.entry_horario.pack(side=tk.LEFT)

        # Countdown até próximo disparo
        self.lbl_proximo = tk.Label(
            frame_hr, text="",
            bg=self.cores["bg_principal"],
            fg=self.cores["fg_subtexto"],
            font=self.fontes["pequeno"],
        )
        self.lbl_proximo.pack(side=tk.LEFT, padx=(10, 0))

        # Checkboxes de comportamento
        self.var_envio_auto = tk.BooleanVar(
            value=config.get("envio_automatico", "true").lower() == "true")
        ttk.Checkbutton(sched_frame,
                        text="Ativar envio automático diário",
                        variable=self.var_envio_auto).grid(
            row=1, column=0, columnspan=3, padx=12, pady=3, sticky="w")

        self.var_simulacao = tk.BooleanVar(
            value=config.get("modo_simulacao", "false").lower() == "true")
        ttk.Checkbutton(sched_frame,
                        text="Modo Simulação (registra logs sem enviar Telegram real)",
                        variable=self.var_simulacao).grid(
            row=2, column=0, columnspan=3, padx=12, pady=3, sticky="w")

        self.var_background = tk.BooleanVar(
            value=config.get("executar_background", "false").lower() == "true")
        ttk.Checkbutton(sched_frame,
                        text="Minimizar ao fechar (continua em background com agendador ativo)",
                        variable=self.var_background).grid(
            row=3, column=0, columnspan=3, padx=12, pady=3, sticky="w")

        # ── Teste de disparo em horário específico ─────────────────────────
        teste_frame = ttk.LabelFrame(interior, text=" Teste de Disparo ")
        teste_frame.grid(row=2, column=0, padx=16, pady=6, sticky="ew")
        teste_frame.columnconfigure(2, weight=1)

        ttk.Label(teste_frame,
                  text="Agendar disparo de teste para:").grid(
            row=0, column=0, padx=12, pady=8, sticky="w")

        self.entry_horario_teste = ttk.Entry(teste_frame, width=8)
        self.entry_horario_teste.insert(0, "")
        self.entry_horario_teste.grid(row=0, column=1, padx=6, pady=8)
        ttk.Label(teste_frame, text="HH:MM (hoje)").grid(
            row=0, column=2, padx=0, sticky="w")

        self.lbl_status_teste = tk.Label(
            teste_frame, text="",
            bg=self.cores["bg_principal"],
            fg=self.cores["fg_subtexto"],
            font=self.fontes["pequeno"],
        )
        self.lbl_status_teste.grid(row=1, column=0, columnspan=3,
                                   padx=12, pady=(0, 4), sticky="w")

        frame_btns_teste = ttk.Frame(teste_frame)
        frame_btns_teste.grid(row=2, column=0, columnspan=3,
                              padx=12, pady=(0, 10), sticky="w")

        ttk.Button(frame_btns_teste,
                   text="⏱ Agendar teste único",
                   style="Primary.TButton",
                   command=self._agendar_teste_horario).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(frame_btns_teste,
                   text="▶ Disparar agora",
                   style="Neutral.TButton",
                   command=self._enviar_agora).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(frame_btns_teste,
                   text="🔧 Teste Telegram",
                   style="Neutral.TButton",
                   command=self._enviar_teste).pack(side=tk.LEFT)

        # ── Seção: Interface ───────────────────────────────────────────────
        tema_frame = ttk.LabelFrame(interior, text=" Interface ")
        tema_frame.grid(row=3, column=0, padx=16, pady=6, sticky="ew")

        ttk.Label(tema_frame, text="Tema:").grid(
            row=0, column=0, padx=12, pady=8, sticky="w")
        self.var_tema = tk.StringVar(value=config.get("tema_interface", "dark"))
        ttk.Radiobutton(tema_frame, text="🌑 Dark",
                        variable=self.var_tema, value="dark").grid(
            row=0, column=1, padx=8)
        ttk.Radiobutton(tema_frame, text="☀️ Light",
                        variable=self.var_tema, value="light").grid(
            row=0, column=2, padx=8)

        # ── Botões de ação ─────────────────────────────────────────────────
        btn_frame = ttk.Frame(interior)
        btn_frame.grid(row=4, column=0, padx=16, pady=12, sticky="ew")

        ttk.Button(btn_frame, text="💾 Salvar Configurações",
                   style="Primary.TButton",
                   command=self._salvar_configuracoes).pack(side=tk.LEFT, padx=4)
        ttk.Button(btn_frame, text="💾 Fazer Backup",
                   style="Neutral.TButton",
                   command=self._fazer_backup).pack(side=tk.LEFT, padx=4)

        # Inicia o tick do countdown
        self._tick_countdown()

    def _tick_countdown(self) -> None:
        """
        Atualiza o label de countdown até o próximo disparo a cada 30s.
        Chama a si mesmo via root.after para manter o ciclo vivo.
        """
        try:
            if self.agendador and self.agendador.esta_rodando():
                prox = self.agendador.proxima_execucao()
                if prox:
                    from datetime import datetime as _dt
                    delta = prox - _dt.now()
                    total_min = int(delta.total_seconds() // 60)
                    hh, mm = divmod(max(total_min, 0), 60)
                    self.lbl_proximo.config(
                        text=f"  — próximo disparo: {prox.strftime('%H:%M')} "
                             f"(em {hh:02d}h{mm:02d}m)",
                        fg=self.cores["sucesso"],
                    )
                else:
                    self.lbl_proximo.config(
                        text="  — próximo disparo: calculando...",
                        fg=self.cores["fg_subtexto"],
                    )
            else:
                self.lbl_proximo.config(
                    text="  — agendador inativo",
                    fg=self.cores["fg_subtexto"],
                )
        except Exception:
            pass
        # Reagenda a atualização a cada 30 segundos
        self.winfo_toplevel().after(30_000, self._tick_countdown)

    def _agendar_teste_horario(self) -> None:
        """Agenda um disparo único de teste para o horário informado (hoje)."""
        horario = self.entry_horario_teste.get().strip()
        try:
            h, m = [int(x) for x in horario.split(":")]
            assert 0 <= h <= 23 and 0 <= m <= 59
        except Exception:
            messagebox.showerror(
                "FraterLink",
                "Horário inválido. Use HH:MM (ex: 14:30)"
            )
            return

        if not self.agendador:
            messagebox.showwarning("FraterLink", "Agendador não disponível.")
            return

        self.agendador.agendar_teste_unico(
            horario,
            self._executar_verificacao_aniversarios,
            callback_ui=lambda msg: self.winfo_toplevel().after(
                0, lambda: self.lbl_status_teste.config(
                    text=msg, fg=self.cores["sucesso"]
                )
            ),
        )
        self.lbl_status_teste.config(
            text=f"⏱ Disparo de teste agendado para {horario} (hoje)",
            fg=self.cores["aviso"],
        )

    def _salvar_configuracoes(self) -> None:
        """Salva todas as configurações e reinicia o agendador se necessário."""
        horario = self.entry_horario.get().strip()
        try:
            h, m = horario.split(":")
            assert 0 <= int(h) <= 23 and 0 <= int(m) <= 59
        except Exception:
            messagebox.showerror(
                "FraterLink",
                "Horário inválido. Use o formato HH:MM (ex: 08:00)"
            )
            return

        configs = {
            "nome_loja": self.entry_nome_loja.get().strip(),
            "telegram_bot_token": self.entry_bot_token.get().strip(),
            "telegram_group_id": self.entry_group_id.get().strip(),
            "horario_envio": horario,
            "envio_automatico": str(self.var_envio_auto.get()).lower(),
            "modo_simulacao": str(self.var_simulacao.get()).lower(),
            "tema_interface": self.var_tema.get(),
            "executar_background": str(self.var_background.get()).lower(),
        }

        if db.salvar_config(configs):
            messagebox.showinfo(
                "FraterLink",
                "Configurações salvas!\n\n"
                "Alterações de tema têm efeito no próximo restart."
            )
            if self.agendador:
                if configs["envio_automatico"] == "true":
                    self.agendador.alterar_horario(horario)
                    if self.callback_atualizar_status:
                        self.callback_atualizar_status(True)
                else:
                    self.agendador.parar()
                    if self.callback_atualizar_status:
                        self.callback_atualizar_status(False)
        else:
            messagebox.showerror("FraterLink", "Erro ao salvar configurações.")

    def _enviar_agora(self) -> None:
        """Força execução imediata do envio de felicitações."""
        if self.callback_enviar_agora:
            self.callback_enviar_agora()
        else:
            messagebox.showwarning("FraterLink", "Função de envio não disponível.")

    def _enviar_teste(self) -> None:
        """Envia mensagem de teste para o grupo configurado."""
        from telegram_bot.bot_sender import testar_conexao, validar_token
        config = db.obter_config()
        token = self.entry_bot_token.get().strip() or config.get("telegram_bot_token", "")
        group_id = self.entry_group_id.get().strip() or config.get("telegram_group_id", "")
        if not token or not group_id:
            messagebox.showwarning(
                "FraterLink", "Configure o Bot Token e o Group ID antes de testar.")
            return
        if not validar_token(token):
            messagebox.showerror(
                "FraterLink", "Token do bot parece inválido. Verifique o formato.")
            return

        def _exec():
            sucesso, detalhes = testar_conexao(token, group_id)
            msg = "✅ Mensagem de teste enviada!" if sucesso else f"❌ Falha:\n{detalhes}"
            icon = messagebox.showinfo if sucesso else messagebox.showerror
            self.winfo_toplevel().after(0, lambda: icon("FraterLink", msg))

        threading.Thread(target=_exec, daemon=True).start()
        messagebox.showinfo("FraterLink", "Enviando mensagem de teste… aguarde.")

    def _fazer_backup(self) -> None:
        """Cria backup do banco de dados."""
        if db.fazer_backup():
            messagebox.showinfo("FraterLink", "Backup criado em database/backups/")
        else:
            messagebox.showerror(
                "FraterLink", "Erro ao criar backup (verifique se o arquivo existe).")

    def _executar_verificacao_aniversarios(self) -> None:
        """
        Lógica principal de verificação e envio.
        Chamada pelo agendador diariamente.
        """
        from telegram_bot.bot_sender import enviar_mensagem_sync
        from utils.message_templates import gerar_mensagem_membro, gerar_mensagem_parente

        config = db.obter_config()
        nome_loja = config.get("nome_loja", "Nossa Loja")
        token = config.get("telegram_bot_token", "")
        group_id = config.get("telegram_group_id", "")
        modo_simulacao = config.get("modo_simulacao", "false").lower() == "true"

        aniversariantes = db.obter_aniversariantes_hoje()

        if not aniversariantes:
            log.info("Nenhum aniversariante hoje.")
            return

        for item in aniversariantes:
            tipo = item["tipo"]
            dest = item["destinatario"]
            membro = item["membro"]

            id_dest = str(dest.get("id", ""))
            nome_dest = dest.get("nome_completo", "")
            nome_membro = membro.get("nome_completo", "")
            sexo_membro = membro.get("sexo", "M")

            msg_custom = db.obter_mensagem_personalizada(tipo, id_dest)

            if msg_custom:
                mensagem = msg_custom
                log.info(f"Usando mensagem personalizada para {nome_dest}")
            elif tipo == "membro":
                mensagem = gerar_mensagem_membro(nome_loja, nome_dest, sexo_membro)
            else:
                tipo_parentesco = dest.get("tipo_parentesco", "Filhos")
                sexo_parente = dest.get("sexo", "M")
                mensagem = gerar_mensagem_parente(
                    nome_loja, nome_dest, tipo_parentesco,
                    sexo_parente, nome_membro, sexo_membro
                )

            if modo_simulacao:
                log.info(f"[SIMULAÇÃO] Mensagem para {nome_dest}: {mensagem[:60]}...")
                db.registrar_log_envio(nome_dest, mensagem, "SIMULADO", "Modo simulação ativo")
            else:
                if not token or not group_id:
                    log.error("Token ou Group ID não configurados. Impossível enviar.")
                    db.registrar_log_envio(nome_dest, mensagem, "FALHA", "Token/Group ID ausentes")
                    continue

                sucesso, detalhes = enviar_mensagem_sync(token, group_id, mensagem)
                status = "ENVIADO" if sucesso else "FALHA"
                db.registrar_log_envio(nome_dest, mensagem, status, detalhes)