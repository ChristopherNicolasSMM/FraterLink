# ui/main_window.py
# Interface gráfica principal do FraterLink usando Tkinter.
# Organizada em abas: Dashboard, Membros, Parentes, Templates, Configurações, Logs.

import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

import database.excel_handler as db
from utils.logger import log
from ui.themes import EstilosApp
from ui.main_window_sub_screen import AbaDashboard, AbaMembros, AbaParentes, AbaTemplates, AbaConfiguracoes, AbaLogs

class FraterLinkApp:
    """Janela principal da aplicação FraterLink."""

    def __init__(self, root: tk.Tk, agendador=None) -> None:
        self.root = root
        self.agendador = agendador

        # Inicializa gerenciador de estilos
        self.estilos = EstilosApp(root)

        # Carrega tema da configuração
        config = db.obter_config()
        tema = config.get("tema_interface", "dark")

        # Configura tudo de uma vez (tema, janela, estilos, combobox)
        self.estilos.configurar_tudo(tema)
        
        # Configuração para o Icone da janela
        self.estilos.configurar_icone("assets/icons/fraterlink.ico")

        # Obtém cores e fontes para uso nas abas
        self.cores = self.estilos.get_cores()
        self.fontes = self.estilos.get_fontes()
        self.tema_atual = tema

        # Constrói a interface
        self._construir_interface()

        # Inicializa o agendador se ativado
        self._iniciar_agendador_se_necessario()

        log.info("Interface gráfica inicializada.")

    # -----------------------------------------------------------------------
    # Construção da interface
    # -----------------------------------------------------------------------
    def _construir_interface(self) -> None:
        """Constrói a estrutura principal com header e notebook."""
        # Header
        header = tk.Frame(self.root, bg=self.cores["bg_header"], pady=8)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="🔗 FraterLink",
            bg=self.cores["bg_header"],
            fg=self.cores["destaque"],
            font=self.fontes["titulo"]
        ).pack(side=tk.LEFT, padx=16)

        self.lbl_status_agendador = tk.Label(
            header,
            text="⏰ Agendador: inativo",
            bg=self.cores["bg_header"],
            fg=self.cores["fg_subtexto"],
            font=self.fontes["pequeno"]
        )
        self.lbl_status_agendador.pack(side=tk.RIGHT, padx=16)

        # Notebook principal
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=8)

        # Cria cada aba (instancia as classes)
        self.aba_dashboard = AbaDashboard(self.notebook, self.cores, self.fontes, self.agendador)
        self.notebook.add(self.aba_dashboard, text="  📊 Dashboard  ")

        self.aba_membros = AbaMembros(self.notebook, self.cores, self.fontes)
        self.notebook.add(self.aba_membros, text="  👥 Membros  ")

        self.aba_parentes = AbaParentes(self.notebook, self.cores, self.fontes)
        self.notebook.add(self.aba_parentes, text="  👨‍👩‍👧 Parentes  ")

        self.aba_templates = AbaTemplates(self.notebook, self.cores, self.fontes)
        self.notebook.add(self.aba_templates, text="  ✉️ Templates  ")

        self.aba_configuracoes = AbaConfiguracoes(
            self.notebook, self.cores, self.fontes, 
            agendador=self.agendador,
            callback_atualizar_status=self._atualizar_status_agendador,
            callback_enviar_agora=self._enviar_agora
        )
        self.notebook.add(self.aba_configuracoes, text="  ⚙️ Configurações  ")

        self.aba_logs = AbaLogs(self.notebook, self.cores, self.fontes)
        self.notebook.add(self.aba_logs, text="  📋 Logs  ")

    # -----------------------------------------------------------------------
    # Agendador
    # -----------------------------------------------------------------------
    def _iniciar_agendador_se_necessario(self) -> None:
        """Inicia o agendador se configurado para envio automático."""
        if not self.agendador:
            return

        config = db.obter_config()
        if config.get("envio_automatico", "true").lower() == "true":
            horario = config.get("horario_envio", "08:00")
            self.agendador.configurar(horario, self._executar_verificacao_aniversarios)
            self.agendador.iniciar()
            self._atualizar_status_agendador(True)

    def _atualizar_status_agendador(self, ativo: bool) -> None:
        """Atualiza o label de status do agendador no header."""
        config = db.obter_config()
        horario = config.get("horario_envio", "08:00")
        if ativo:
            self.lbl_status_agendador.config(
                text=f"⏰ Agendador: ativo ({horario})",
                fg=self.cores["sucesso"]
            )
        else:
            self.lbl_status_agendador.config(
                text="⏰ Agendador: inativo",
                fg=self.cores["fg_subtexto"]
            )

    def _enviar_agora(self) -> None:
        """Força execução imediata do envio de felicitações."""
        if self.agendador:
            self.agendador.executar_agora()
            messagebox.showinfo("FraterLink", "Verificação iniciada em background!")
        else:
            messagebox.showwarning("FraterLink", "Agendador não inicializado.")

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

            # Verifica se há mensagem personalizada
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

        # Atualiza UI na thread principal
        self.root.after(0, self.aba_logs._carregar_logs)
        if hasattr(self, 'aba_dashboard'):
            self.root.after(0, self.aba_dashboard._atualizar_dashboard)