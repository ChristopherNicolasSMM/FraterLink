# windows_service.py
# Servico Windows para o FraterLink (modo headless).
# Instala dependências automaticamente se necessário.

import sys
import os
import time
import subprocess
from pathlib import Path

# Garante que o diretorio do projeto esta no path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

# Muda o CWD para o diretorio do projeto (necessario para paths relativos)
os.chdir(BASE_DIR)


# ============================================================
# AUTO-INSTALAÇÃO DE DEPENDÊNCIAS
# ============================================================

REQUIRED_PACKAGES = [
    "pywin32",
    "python-telegram-bot",
    "pandas",
    "openpyxl",
    "schedule",
    "python-dotenv",
]

def instalar_pacote(pacote: str) -> bool:
    """
    Instala um pacote Python via pip.
    Retorna True se instalado com sucesso.
    """
    print(f"📦 Instalando: {pacote}...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", pacote],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        print(f"✅ {pacote} instalado com sucesso!")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Erro ao instalar {pacote}")
        return False


def verificar_e_instalar_dependencias() -> bool:
    """
    Verifica se as dependências estão instaladas.
    Instala automaticamente as que faltam.
    Retorna True se todas estão OK.
    """
    print("=" * 50)
    print("🔍 Verificando dependências do FraterLink...")
    print("=" * 50)
    
    faltando = []
    
    for pacote in REQUIRED_PACKAGES:
        try:
            # Tenta importar o pacote
            if pacote == "pywin32":
                import win32serviceutil
            elif pacote == "python-telegram-bot":
                import telegram
            elif pacote == "pandas":
                import pandas
            elif pacote == "openpyxl":
                import openpyxl
            elif pacote == "schedule":
                import schedule
            elif pacote == "python-dotenv":
                import dotenv
            else:
                __import__(pacote)
            print(f"✅ {pacote} - OK")
        except ImportError:
            print(f"⚠️ {pacote} - NÃO ENCONTRADO")
            faltando.append(pacote)
    
    if not faltando:
        print("=" * 50)
        print("✅ Todas as dependências estão instaladas!")
        print("=" * 50)
        return True
    
    print("\n" + "=" * 50)
    print(f"📦 Instalando {len(faltando)} dependência(s) faltantes...")
    print("=" * 50)
    
    for pacote in faltando:
        if not instalar_pacote(pacote):
            print(f"\n❌ Falha crítica: não foi possível instalar {pacote}")
            print("   Instale manualmente com: pip install " + pacote)
            return False
    
    print("\n" + "=" * 50)
    print("✅ Todas as dependências foram instaladas!")
    print("=" * 50)
    return True


def garantir_dependencias_antes_servico():
    """
    Função chamada antes de iniciar o serviço.
    Garante que as dependências estão instaladas.
    """
    if not verificar_e_instalar_dependencias():
        print("\n❌ ERRO: Dependências não puderam ser instaladas.")
        print("   Instale manualmente com:")
        print(f"   {sys.executable} -m pip install {' '.join(REQUIRED_PACKAGES)}")
        sys.exit(1)


# ============================================================
# VERIFICAÇÃO INICIAL DO PYWIN32
# ============================================================

# Verifica pywin32 primeiro (necessário para o serviço)
try:
    import win32serviceutil
    import win32service
    import win32event
    import servicemanager
    import socket
    PYWIN32_DISPONIVEL = True
except ImportError:
    PYWIN32_DISPONIVEL = False
    print("⚠️ pywin32 não encontrado. Tentando instalar...")
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "pywin32"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        # Tenta importar novamente
        import win32serviceutil
        import win32service
        import win32event
        import servicemanager
        import socket
        PYWIN32_DISPONIVEL = True
        print("✅ pywin32 instalado com sucesso!")
    except Exception as e:
        print(f"❌ Não foi possível instalar pywin32 automaticamente: {e}")
        PYWIN32_DISPONIVEL = False


# Nome e display do servico
SERVICO_NOME    = "FraterLink"
SERVICO_DISPLAY = "FraterLink — Felicitacoes Masonicas"
SERVICO_DESCRICAO = (
    "Envia automaticamente mensagens de aniversario via Telegram "
    "para membros e parentes de lojas masonicas."
)


def _executar_logica_background() -> None:
    """
    Logica de negocio rodando em background.
    Importada aqui (lazy) para nao falhar se servico for instalado
    sem todas as dependencias de runtime.
    """
    # Garante dependências antes de executar a lógica
    verificar_e_instalar_dependencias()
    
    try:
        from utils.logger import log
        import database.excel_handler as db
        from scheduler.job_scheduler import agendador

        log.info("Servico FraterLink iniciando logica de background...")

        db.inicializar_banco()

        config = db.obter_config()
        horario = config.get("horario_envio", "08:00")

        from main import _verificacao_aniversarios_headless
        agendador.configurar(horario, _verificacao_aniversarios_headless)
        agendador.iniciar()

        log.info(f"Servico FraterLink ativo. Verificacao diaria as {horario}.")
        return agendador

    except Exception as e:
        if PYWIN32_DISPONIVEL:
            servicemanager.LogErrorMsg(f"FraterLink: erro ao iniciar logica: {e}")
        raise


if PYWIN32_DISPONIVEL:

    class FraterLinkService(win32serviceutil.ServiceFramework):
        """Classe do servico Windows."""

        _svc_name_        = SERVICO_NOME
        _svc_display_name_ = SERVICO_DISPLAY
        _svc_description_  = SERVICO_DESCRICAO

        def __init__(self, args):
            win32serviceutil.ServiceFramework.__init__(self, args)
            self._stop_event = win32event.CreateEvent(None, 0, 0, None)
            socket.setdefaulttimeout(60)
            self._agendador = None

        def SvcStop(self):
            """Chamado pelo SCM quando o servico deve parar."""
            self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
            win32event.SetEvent(self._stop_event)
            if self._agendador:
                try:
                    self._agendador.parar()
                except Exception:
                    pass
            servicemanager.LogInfoMsg("FraterLink: servico parado.")

        def SvcDoRun(self):
            """Ponto de entrada do servico — roda em background."""
            servicemanager.LogMsg(
                servicemanager.EVENTLOG_INFORMATION_TYPE,
                servicemanager.PYS_SERVICE_STARTED,
                (self._svc_name_, "")
            )
            servicemanager.LogInfoMsg("FraterLink: servico iniciado.")

            try:
                self._agendador = _executar_logica_background()
            except Exception as e:
                servicemanager.LogErrorMsg(f"FraterLink: falha ao iniciar: {e}")
                return

            while True:
                resultado = win32event.WaitForSingleObject(
                    self._stop_event, 60_000)
                if resultado == win32event.WAIT_OBJECT_0:
                    break

            servicemanager.LogInfoMsg("FraterLink: encerrando servico.")


def modo_debug() -> None:
    """
    Executa o servico no terminal sem instalar (para testar).
    """
    print("=" * 50)
    print("🔧 FraterLink Servico - MODO DEBUG")
    print("=" * 50)
    
    # Verifica dependências antes de iniciar
    if not verificar_e_instalar_dependencias():
        print("\n❌ Dependências faltando. Instale manualmente.")
        return
    
    print("\n✅ Iniciando logica de background no terminal...")
    print("⚠️  Pressione Ctrl+C para parar.")
    print("-" * 50)
    
    try:
        agendador = _executar_logica_background()
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n" + "-" * 50)
        print("⏹️ Parando...")
        try:
            agendador.parar()
        except Exception:
            pass
        print("✅ Servico parado com sucesso!")


if __name__ == "__main__":
    args = sys.argv[1:]

    if not PYWIN32_DISPONIVEL:
        print("=" * 50)
        print("❌ ERRO: pywin32 nao pode ser instalado automaticamente")
        print("=" * 50)
        print("\nInstale manualmente com:")
        print(f"  {sys.executable} -m pip install pywin32")
        print("\nOu use o modo background sem servico:")
        print("  python main.py --background")
        sys.exit(1)

    if "debug" in args:
        modo_debug()
    elif "install" in args or "start" in args:
        # Verifica dependências antes de instalar/iniciar
        verificar_e_instalar_dependencias()
        win32serviceutil.HandleCommandLine(FraterLinkService)
    else:
        win32serviceutil.HandleCommandLine(FraterLinkService)