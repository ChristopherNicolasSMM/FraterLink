# telegram/bot_sender.py
# Módulo responsável pelo envio de mensagens via Telegram Bot API.
# Usa python-telegram-bot v20+ com retry automático.

import asyncio
import time
from typing import Optional

from utils.logger import log

MAX_TENTATIVAS = 3
DELAY_ENTRE_TENTATIVAS = 5  # segundos


def _normalizar_chat_id(chat_id):
    """
    Normaliza o chat_id para o formato correto (int ou string).
    Grupos do Telegram são números negativos.
    """
    if chat_id is None:
        return None
    
    # Se for dicionário, extrai o valor
    if isinstance(chat_id, dict):
        for key in ['valor', 'id', 'chat_id', 'group_id']:
            if key in chat_id:
                return _normalizar_chat_id(chat_id[key])
        # Se não encontrar, converte para string
        return str(chat_id) if chat_id else None
    
    # Se for string, tenta converter para int
    if isinstance(chat_id, str):
        chat_id = chat_id.strip()
        if not chat_id:
            return None
        # Remove espaços e caracteres estranhos
        chat_id = chat_id.replace(' ', '').replace("'", '').replace('"', '')
        try:
            # Tenta converter para int (grupos são negativos)
            return int(chat_id)
        except ValueError:
            # Se não for número, mantém como string (para @username)
            return chat_id if chat_id.startswith('@') else None
    
    # Se for número, retorna como int
    if isinstance(chat_id, (int, float)):
        return int(chat_id)
    
    return None

def enviar_mensagem_sync(token: str, chat_id, texto: str) -> tuple[bool, str]:
    """
    Versão síncrona do envio de mensagem. Cria um event loop temporário.
    Retorna (sucesso: bool, detalhes: str).
    """
    # Normaliza o chat_id ANTES de usar
    chat_id_normalizado = _normalizar_chat_id(chat_id)
    
    if chat_id_normalizado is None:
        msg_erro = f"Chat ID inválido: {chat_id} (tipo: {type(chat_id).__name__})"
        log.error(msg_erro)
        return False, msg_erro
    
    log.info(f"Chat ID normalizado: {chat_id_normalizado} (original: {chat_id})")
    
    try:
        resultado = asyncio.run(_enviar_com_retry(token, chat_id_normalizado, texto))
        return resultado
    except Exception as e:
        msg_erro = f"Erro inesperado ao enviar mensagem: {e}"
        log.error(msg_erro)
        return False, msg_erro

async def _enviar_com_retry(token: str, chat_id: int, texto: str) -> tuple[bool, str]:
    """
    Tenta enviar mensagem até MAX_TENTATIVAS vezes com delay entre tentativas.
    """
    from telegram import Bot
    from telegram.error import TelegramError, NetworkError, TimedOut

    for tentativa in range(1, MAX_TENTATIVAS + 1):
        try:
            log.info(f"Tentativa {tentativa}/{MAX_TENTATIVAS} — enviando para chat_id={chat_id}")
            bot = Bot(token=token)
            await bot.send_message(
                chat_id=chat_id,
                text=texto,
                parse_mode=None
            )
            log.info(f"Mensagem enviada com sucesso para chat_id={chat_id}")
            return True, "Enviado com sucesso"

        except (NetworkError, TimedOut) as e:
            log.warning(f"Erro de rede na tentativa {tentativa}: {e}")
            if tentativa < MAX_TENTATIVAS:
                log.info(f"Aguardando {DELAY_ENTRE_TENTATIVAS}s antes de tentar novamente...")
                await asyncio.sleep(DELAY_ENTRE_TENTATIVAS)

        except TelegramError as e:
            msg_erro = f"Erro do Telegram: {e}"
            log.error(msg_erro)
            return False, msg_erro

        except Exception as e:
            msg_erro = f"Erro inesperado: {e}"
            log.error(msg_erro)
            return False, msg_erro

    return False, f"Falha após {MAX_TENTATIVAS} tentativas"

def testar_conexao(token: str, chat_id: str) -> tuple[bool, str]:
    """
    Envia mensagem de teste para verificar se bot e grupo estão configurados corretamente.
    """
    mensagem_teste = (
        "🔧 *FraterLink — Teste de Conexão*\n\n"
        "✅ Bot configurado e funcionando corretamente!\n"
        "Este é um envio de teste do sistema FraterLink."
    )
    return enviar_mensagem_sync(token, chat_id, mensagem_teste)

def validar_token(token: str) -> bool:
    """Verifica formato básico do token (não faz requisição)."""
    if not token or not isinstance(token, str):
        return False
    # Remove espaços
    token = token.strip()
    # Formato esperado: NNNNNNNNNN:XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
    if ":" not in token:
        return False
    partes = token.split(":")
    if len(partes) != 2:
        return False
    if not partes[0].isdigit():
        return False
    if len(partes[1]) < 10:
        return False
    return True