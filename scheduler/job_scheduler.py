# scheduler/job_scheduler.py
# Agendamento diario de verificacao e envio de felicitacoes de aniversario.
# v3: adiciona proxima_execucao(), agendar_teste_unico(), e suporte a headless.

import threading
import time
from datetime import datetime, timedelta
from typing import Optional, Callable

import schedule

from utils.logger import log


class AgendadorFraterLink:
    """
    Gerencia o agendamento diario de verificacao de aniversarios.
    Roda em thread separada para nao bloquear a interface grafica.
    Suporta modo headless (sem UI) para uso como servico Windows.
    """

    def __init__(self) -> None:
        self._thread: Optional[threading.Thread] = None
        self._rodando: bool = False
        self._horario_atual: str = "08:00"
        self._callback_verificacao: Optional[Callable] = None
        self._ultima_execucao: Optional[datetime] = None
        self._proximo_disparo: Optional[datetime] = None

    def configurar(self, horario: str, callback: Callable) -> None:
        """Define horario de execucao e funcao a ser chamada."""
        self._horario_atual = horario
        self._callback_verificacao = callback
        log.info(f"Agendador configurado para executar as {horario}")

    def iniciar(self) -> None:
        """Inicia o agendador em thread separada (daemon)."""
        if self._rodando:
            log.warning("Agendador ja esta em execucao.")
            return
        if not self._callback_verificacao:
            log.error("Nenhum callback configurado.")
            return

        schedule.clear("diario")
        schedule.every().day.at(self._horario_atual).do(
            self._executar_verificacao).tag("diario")

        self._proximo_disparo = self._calcular_proximo_disparo(self._horario_atual)
        log.info(f"Agendador iniciado - proximo disparo: "
                 f"{self._proximo_disparo.strftime('%d/%m %H:%M') if self._proximo_disparo else '?'}")

        self._rodando = True
        self._thread = threading.Thread(
            target=self._loop_agendador,
            name="FraterLinkScheduler",
            daemon=True,
        )
        self._thread.start()

    def parar(self) -> None:
        """Para o agendador."""
        self._rodando = False
        schedule.clear("diario")
        log.info("Agendador parado.")

    def alterar_horario(self, novo_horario: str) -> None:
        """Atualiza o horario e reinicia o agendador."""
        log.info(f"Alterando horario: {self._horario_atual} -> {novo_horario}")
        self.parar()
        self._horario_atual = novo_horario
        if self._callback_verificacao:
            self.iniciar()

    def esta_rodando(self) -> bool:
        return self._rodando

    def proxima_execucao(self) -> Optional[datetime]:
        """Retorna o datetime do proximo disparo agendado."""
        return self._proximo_disparo

    def ultima_execucao(self) -> Optional[datetime]:
        """Retorna quando foi o ultimo disparo."""
        return self._ultima_execucao

    def executar_agora(self) -> None:
        """Forca execucao imediata (thread separada)."""
        log.info("Execucao manual solicitada.")
        threading.Thread(
            target=self._executar_verificacao,
            name="FraterLinkManualRun",
            daemon=True,
        ).start()

    def agendar_teste_unico(
        self,
        horario: str,
        callback: Optional[Callable] = None,
        callback_ui: Optional[Callable] = None,
    ) -> None:
        """
        Agenda um disparo unico de TESTE para um horario especifico HOJE.
        Nao interfere com o agendamento diario normal.
        horario: "HH:MM"
        callback_ui: chamada de volta para atualizar UI apos disparo
        """
        cb = callback or self._callback_verificacao
        if not cb:
            log.error("Nenhum callback para o teste.")
            return

        alvo = self._calcular_proximo_disparo(horario)
        if alvo is None:
            log.error(f"Horario invalido para teste: {horario}")
            return

        # Cancela teste anterior se houver
        schedule.clear("teste_unico")

        schedule.every().day.at(horario).do(
            self._disparar_teste, cb=cb, callback_ui=callback_ui
        ).tag("teste_unico")

        delta_min = int((alvo - datetime.now()).total_seconds() // 60)
        log.info(f"Teste unico agendado para {horario} (em {delta_min} min)")

        # Se agendador diario nao esta rodando, cria thread temporaria
        if not self._rodando:
            threading.Thread(
                target=self._loop_teste_unico,
                name="FraterLinkTesteUnico",
                daemon=True,
            ).start()

    def executar_headless(self, callback: Callable) -> None:
        """
        Modo headless: configura e bloqueia a thread corrente.
        Use em main headless ou servico Windows.
        """
        self._callback_verificacao = callback
        self.iniciar()
        log.info("FraterLink rodando em modo headless (Ctrl+C para parar).")
        try:
            while True:
                time.sleep(60)
        except (KeyboardInterrupt, SystemExit):
            log.info("Headless: encerrando.")
            self.parar()

    # -----------------------------------------------------------------------
    # Internos
    # -----------------------------------------------------------------------

    def _loop_agendador(self) -> None:
        """Loop principal - checa schedule a cada 30s."""
        log.debug("Thread do agendador iniciada.")
        while self._rodando:
            schedule.run_pending()
            self._proximo_disparo = self._calcular_proximo_disparo(self._horario_atual)
            time.sleep(30)
        log.debug("Thread do agendador encerrada.")

    def _loop_teste_unico(self) -> None:
        """Loop temporario so para o teste unico."""
        log.debug("Thread de teste unico iniciada.")
        limite = datetime.now() + timedelta(hours=24)
        while datetime.now() < limite:
            schedule.run_pending()
            if not schedule.get_jobs("teste_unico"):
                break
            time.sleep(20)
        schedule.clear("teste_unico")
        log.debug("Thread de teste unico encerrada.")

    def _executar_verificacao(self) -> None:
        """Callback executado pelo schedule diario."""
        agora = datetime.now().strftime("%d/%m/%Y %H:%M")
        log.info(f"[{agora}] Executando verificacao de aniversarios...")
        self._ultima_execucao = datetime.now()
        self._proximo_disparo = self._calcular_proximo_disparo(self._horario_atual)
        try:
            if self._callback_verificacao:
                self._callback_verificacao()
        except Exception as e:
            log.error(f"Erro durante verificacao: {e}")

    def _disparar_teste(self, cb: Callable, callback_ui: Optional[Callable]):
        """Executa o callback de teste e cancela o job unico."""
        log.info("Disparo de TESTE executado.")
        try:
            cb()
        except Exception as e:
            log.error(f"Erro no disparo de teste: {e}")
        finally:
            if callback_ui:
                try:
                    callback_ui("Disparo de teste executado!")
                except Exception:
                    pass
        return schedule.CancelJob

    @staticmethod
    def _calcular_proximo_disparo(horario: str) -> Optional[datetime]:
        """
        Calcula datetime do proximo disparo.
        Se ja passou hoje, retorna amanha.
        """
        try:
            h, m = [int(x) for x in horario.split(":")]
            agora = datetime.now()
            candidato = agora.replace(hour=h, minute=m, second=0, microsecond=0)
            if candidato <= agora:
                candidato += timedelta(days=1)
            return candidato
        except Exception:
            return None


# Instancia global do agendador
agendador = AgendadorFraterLink()
