# main.py
# Ponto de entrada principal do FraterLink.
#
# Modos de execucao:
#   python main.py                  -> Interface grafica (padrao)
#   python main.py --background     -> Sem UI, apenas agendador (headless)
#   python main.py --install-service -> Instala servico Windows (requer pywin32)
#   python main.py --remove-service  -> Remove servico Windows

import os
import sys
import tkinter as tk
from pathlib import Path

# Garante que o diretorio raiz esta no sys.path
sys.path.insert(0, str(Path(__file__).parent))

# Carrega variaveis de ambiente do .env (se existir)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from utils.logger import log
import database.excel_handler as db
from scheduler.job_scheduler import agendador


def _aplicar_env_ao_banco() -> None:
    """
    Aplica variaveis do .env como configuracoes iniciais no banco,
    apenas se os campos ainda estiverem vazios.
    """
    config_atual = db.obter_config()
    atualizacoes = {}
    mapeamento = {
        "TELEGRAM_BOT_TOKEN": "telegram_bot_token",
        "TELEGRAM_GROUP_ID":  "telegram_group_id",
        "NOME_LOJA":          "nome_loja",
        "HORARIO_ENVIO":      "horario_envio",
        "TEMA_INTERFACE":     "tema_interface",
    }
    for var_env, chave_config in mapeamento.items():
        valor_env = os.getenv(var_env)
        if valor_env and not config_atual.get(chave_config):
            atualizacoes[chave_config] = valor_env
    if atualizacoes:
        db.salvar_config(atualizacoes)
        log.info(f"Configuracoes importadas do .env: {list(atualizacoes.keys())}")


def _verificacao_aniversarios_headless() -> None:
    """
    Funcao de verificacao para modo headless/servico.
    Identica a da UI mas sem atualizacao de widgets.
    """
    from telegram_bot.bot_sender import enviar_mensagem_sync
    from utils.message_templates import gerar_mensagem_membro, gerar_mensagem_parente

    config = db.obter_config()
    nome_loja     = config.get("nome_loja", "Nossa Loja")
    token         = config.get("telegram_bot_token", "")
    group_id      = config.get("telegram_group_id", "")
    modo_simulacao = config.get("modo_simulacao", "false").lower() == "true"

    aniversariantes = db.obter_aniversariantes_hoje()
    if not aniversariantes:
        log.info("Nenhum aniversariante hoje.")
        return

    for item in aniversariantes:
        tipo    = item["tipo"]
        dest    = item["destinatario"]
        membro  = item["membro"]

        id_dest      = str(dest.get("id", ""))
        nome_dest    = dest.get("nome_completo", "")
        nome_membro  = membro.get("nome_completo", "")
        sexo_membro  = membro.get("sexo", "M")
        cargo_membro = membro.get("cargo", "")

        msg_custom = db.obter_mensagem_personalizada(tipo, id_dest)

        if msg_custom:
            mensagem = msg_custom
        elif tipo == "membro":
            mensagem = gerar_mensagem_membro(
                nome_loja, nome_dest, sexo_membro, cargo_membro)
        else:
            tipo_parentesco = dest.get("tipo_parentesco", "filho")
            sexo_parente    = dest.get("sexo", "M")
            mensagem = gerar_mensagem_parente(
                nome_loja, nome_dest, tipo_parentesco,
                sexo_parente, nome_membro, sexo_membro, cargo_membro)

        if modo_simulacao:
            log.info(f"[SIMULACAO] -> {nome_dest}: {mensagem[:60]}...")
            db.registrar_log_envio(nome_dest, mensagem, "SIMULADO", "Modo simulacao")
        else:
            if not token or not group_id:
                log.error("Token ou Group ID ausentes.")
                db.registrar_log_envio(nome_dest, mensagem, "FALHA", "Token/Group ID ausentes")
                continue
            sucesso, detalhes = enviar_mensagem_sync(token, group_id, mensagem)
            status = "ENVIADO" if sucesso else "FALHA"
            db.registrar_log_envio(nome_dest, mensagem, status, detalhes)


def modo_background() -> None:
    """
    Executa o FraterLink sem interface grafica.
    Apenas o agendador roda, verificando aniversarios no horario configurado.
    Util para rodar como servico ou startup task.
    """
    log.info("=" * 55)
    log.info("  FraterLink — Modo Background (headless)")
    log.info("=" * 55)

    try:
        db.inicializar_banco()
    except Exception as e:
        log.critical(f"Falha ao inicializar banco: {e}")
        sys.exit(1)

    _aplicar_env_ao_banco()

    config = db.obter_config()
    horario = config.get("horario_envio", "08:00")

    agendador.configurar(horario, _verificacao_aniversarios_headless)

    log.info(f"Agendador configurado para {horario} diariamente.")
    log.info("Pressione Ctrl+C para encerrar.")

    # Bloqueia a thread principal ate interrupcao
    agendador.executar_headless(_verificacao_aniversarios_headless)


def modo_interface() -> None:
    """Executa a interface grafica Tkinter."""
    from ui.main_window import FraterLinkApp

    log.info("=" * 55)
    log.info("  FraterLink — Interface Grafica")
    log.info("=" * 55)

    try:
        db.inicializar_banco()
    except Exception as e:
        log.critical(f"Falha ao inicializar banco: {e}")
        root_erro = tk.Tk()
        root_erro.withdraw()
        from tkinter import messagebox
        messagebox.showerror(
            "FraterLink — Erro Fatal",
            f"Nao foi possivel inicializar o banco de dados:\n\n{e}\n\n"
            "Verifique se a pasta 'database/' tem permissao de escrita."
        )
        sys.exit(1)

    _aplicar_env_ao_banco()

    root = tk.Tk()

    try:
        app = FraterLinkApp(root, agendador=agendador)
    except Exception as e:
        log.critical(f"Erro ao inicializar interface: {e}")
        from tkinter import messagebox
        messagebox.showerror("FraterLink — Erro", f"Erro ao iniciar interface:\n{e}")
        sys.exit(1)

    config = db.obter_config()

    def _ao_fechar():
        """
        Se 'executar_background' estiver ativo, minimiza em vez de fechar.
        Caso contrario, encerra normalmente.
        """
        if config.get("executar_background", "false").lower() == "true":
            # Minimiza para a barra de tarefas (Windows) ou apenas esconde (outras plataformas)
            root.withdraw()
            log.info("Janela ocultada — agendador continua rodando em background.")
            # Cria um icone de tray simplificado (requer pystray opcional)
            _tentar_tray(root, app)
        else:
            if agendador.esta_rodando():
                agendador.parar()
            root.destroy()
            log.info("FraterLink encerrado.")

    root.protocol("WM_DELETE_WINDOW", _ao_fechar)

    log.info("Interface grafica aberta.")
    try:
        root.mainloop()
    except KeyboardInterrupt:
        log.info("Encerrando por interrupcao do usuario.")
    finally:
        if agendador.esta_rodando():
            agendador.parar()
        log.info("FraterLink encerrado.")


#def _tentar_tray(root: tk.Tk, app) -> None:
#    """
#    Tenta criar um icone na bandeja do sistema usando pystray.
#    Se pystray nao estiver instalado, exibe um aviso.
#    """
#    try:
#        import pystray
#        from PIL import Image, ImageDraw
#
#        # Cria um icone simples (quadrado azul com F)
#        img = Image.new("RGB", (64, 64), color=(30, 100, 200))
#        draw = ImageDraw.Draw(img)
#        draw.text((20, 15), "FL", fill=(255, 255, 255))
#
#        def _mostrar(icon, item):
#            icon.stop()
#            root.after(0, root.deiconify)
#
#        def _encerrar(icon, item):
#            icon.stop()
#            if agendador.esta_rodando():
#                agendador.parar()
#            root.after(0, root.destroy)
#
#        menu = pystray.Menu(
#            pystray.MenuItem("Abrir FraterLink", _mostrar, default=True),
#            pystray.MenuItem("Encerrar",          _encerrar),
#        )
#        icone = pystray.Icon("FraterLink", img, "FraterLink", menu)
#
#        import threading
#        threading.Thread(target=icone.run, daemon=True).start()
#
#    except ImportError:
#        # pystray nao instalado — apenas mantém a janela oculta
#        log.info("pystray nao instalado. Janela minimizada mas sem icone de tray.")
#        log.info("Instale com: pip install pystray pillow")
#


def _tentar_tray(root: tk.Tk, app) -> None:
    """
    Tenta criar um icone na bandeja do sistema usando pystray.
    Carrega o ícone do arquivo assets/fraterlink.ico
    """
    try:
        import pystray
        from PIL import Image
        
        # ============================================================
        # CARREGA E REDIMENSIONA O ÍCONE
        # ============================================================
        icon_path = Path("assets/icons/fraterlink.ico")
        
        if icon_path.exists():
            # Abre o ícone
            img_original = Image.open(icon_path)
            
            # Redimensiona para 64x64 (tamanho padrão do tray)
            # Preserva a proporção e usa resize de alta qualidade
            img = img_original.resize((64, 64), Image.Resampling.LANCZOS)
            
            # Converte para RGB se necessário (alguns .ico têm alpha)
            if img.mode in ('RGBA', 'LA', 'P'):
                # Cria fundo branco para transparência
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = background
            
            log.info(f"Ícone do tray carregado e redimensionado: {icon_path}")
        else:
            # Fallback: cria ícone simples
            log.warning(f"Ícone não encontrado: {icon_path}. Usando ícone padrão.")
            from PIL import ImageDraw, ImageFont
            img = Image.new("RGB", (64, 64), color=(30, 100, 200))
            draw = ImageDraw.Draw(img)
            # Tenta usar fonte maior
            try:
                font = ImageFont.truetype("arial.ttf", 32)
            except:
                font = ImageFont.load_default()
            draw.text((16, 12), "FL", fill=(255, 255, 255), font=font)

        # ============================================================
        # FUNÇÕES DO MENU
        # ============================================================
        def _mostrar(icon, item):
            """Restaura a janela principal"""
            icon.stop()
            root.after(0, root.deiconify)
            root.after(0, root.lift)
            root.after(0, root.focus_force)

        def _encerrar(icon, item):
            """Encerra a aplicação completamente"""
            icon.stop()
            if hasattr(app, 'agendador') and app.agendador and app.agendador.esta_rodando():
                app.agendador.parar()
            root.after(0, root.destroy)
        
        def _minimizar(icon, item):
            """Minimiza para o tray"""
            root.after(0, root.withdraw)
            icon.visible = True

        # ============================================================
        # CONSTRÓI O MENU
        # ============================================================
        menu = pystray.Menu(
            pystray.MenuItem("Abrir FraterLink", _mostrar, default=True),
            pystray.MenuItem("Minimizar para tray", _minimizar),
            pystray.MenuItem("Encerrar", _encerrar),
        )
        
        # Cria o ícone
        icone = pystray.Icon(
            name="FraterLink",
            icon=img,
            title="FraterLink - Sistema de Felicitações Maçônicas",
            menu=menu
        )

        # Executa em thread separada
        import threading
        threading.Thread(target=icone.run, daemon=True).start()
        
        log.info("Ícone do tray criado com sucesso")

    except ImportError as e:
        log.warning(f"Biblioteca não disponível para tray: {e}")
        log.info("Para ícone na bandeja, instale: pip install pystray pillow")
    except Exception as e:
        log.error(f"Erro ao criar ícone do tray: {e}")

def instalar_servico_windows() -> None:
    """Instala o FraterLink como servico Windows usando pywin32."""
    try:
        import subprocess
        script = Path(__file__).parent / "windows_service.py"
        if not script.exists():
            print("ERRO: windows_service.py nao encontrado.")
            sys.exit(1)
        result = subprocess.run(
            [sys.executable, str(script), "install"],
            capture_output=True, text=True
        )
        print(result.stdout)
        if result.returncode != 0:
            print("ERRO:", result.stderr)
            sys.exit(1)
        print("Servico instalado! Use 'sc start FraterLink' para iniciar.")
    except Exception as e:
        print(f"Erro ao instalar servico: {e}")
        sys.exit(1)


def remover_servico_windows() -> None:
    """Remove o servico Windows do FraterLink."""
    try:
        import subprocess
        script = Path(__file__).parent / "windows_service.py"
        result = subprocess.run(
            [sys.executable, str(script), "remove"],
            capture_output=True, text=True
        )
        print(result.stdout)
        if result.returncode != 0:
            print("ERRO:", result.stderr)
        else:
            print("Servico removido com sucesso.")
    except Exception as e:
        print(f"Erro ao remover servico: {e}")


def main() -> None:
    """Ponto de entrada — decide o modo de execucao pelos argumentos."""
    args = sys.argv[1:]

    if "--install-service" in args:
        instalar_servico_windows()
    elif "--remove-service" in args:
        remover_servico_windows()
    elif "--background" in args or "--headless" in args:
        modo_background()
    else:
        modo_interface()


if __name__ == "__main__":
    main()
