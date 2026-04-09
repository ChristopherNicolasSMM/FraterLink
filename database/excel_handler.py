# database/excel_handler.py
# Camada de acesso a dados — usa Excel (pandas + openpyxl) como banco de dados.
# Cria o arquivo automaticamente na primeira execução.

import os
import shutil
from datetime import datetime, date
from pathlib import Path
from typing import Optional

import pandas as pd

from utils.logger import log

# Caminho padrão do arquivo de dados
EXCEL_PATH = Path("database") / "fraterlink_data.xlsx"
BACKUP_DIR = Path("database") / "backups"

# Nomes das planilhas
SHEET_CONFIG    = "config"
SHEET_MEMBROS   = "membros"
SHEET_PARENTES  = "parentes"
SHEET_MENSAGENS = "mensagens_personalizadas"
SHEET_TEMPLATES = "templates"   # id | nome | texto | ativo | ordem




# Adicione esta função após os imports
def _limpar_valor_excel(valor):
    """
    Limpa valores vindos do Excel que podem ser NaN, dict, ou outros tipos.
    Retorna string limpa.
    """
    if valor is None:
        return ""
    if pd.isna(valor):
        return ""
    if isinstance(valor, dict):
        # Se for dicionário, tenta extrair o valor real
        for key in ['valor', 'id', 'group_id', 'chat_id']:
            if key in valor:
                return _limpar_valor_excel(valor[key])
        # Se não encontrar chave, converte para string
        return str(valor) if valor else ""
    if isinstance(valor, (int, float)):
        # Converte número para string (grupo pode ser negativo)
        return str(int(valor)) if valor == int(valor) else str(valor)
    # Converte para string e limpa
    valor_str = str(valor).strip()
    if valor_str.lower() in ['nan', 'none', 'null', '']:
        return ""
    return valor_str





# ---------------------------------------------------------------------------
# Helpers internos
# ---------------------------------------------------------------------------

def _ler_excel() -> dict[str, pd.DataFrame]:
    """Lê todas as planilhas do Excel e retorna dicionário de DataFrames."""
    try:
        xls = pd.ExcelFile(EXCEL_PATH)
        sheets = {}
        for name in [SHEET_CONFIG, SHEET_MEMBROS, SHEET_PARENTES, SHEET_MENSAGENS, SHEET_TEMPLATES]:
            if name in xls.sheet_names:
                sheets[name] = pd.read_excel(xls, sheet_name=name, dtype=str)
            else:
                sheets[name] = pd.DataFrame()
        return sheets
    except Exception as e:
        log.error(f"Erro ao ler Excel: {e}")
        raise


def _salvar_excel(sheets: dict[str, pd.DataFrame]) -> None:
    """Salva todos os DataFrames no arquivo Excel."""
    try:
        EXCEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
            for sheet_name, df in sheets.items():
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        log.debug("Excel salvo com sucesso.")
    except Exception as e:
        log.error(f"Erro ao salvar Excel: {e}")
        raise


# ---------------------------------------------------------------------------
# Inicialização
# ---------------------------------------------------------------------------

def inicializar_banco() -> None:
    """
    Cria o arquivo Excel com estrutura inicial se ele não existir.
    Também garante que todas as colunas necessárias estejam presentes.
    """
    if EXCEL_PATH.exists():
        log.info("Banco de dados Excel já existe. Verificando estrutura...")
        _garantir_estrutura()
        return

    log.info("Criando banco de dados Excel pela primeira vez...")
    EXCEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    config_df = pd.DataFrame([{
        "chave": "nome_loja",         "valor": "Loja Fraternidade Universal"
    }, {
        "chave": "telegram_bot_token","valor": ""
    }, {
        "chave": "telegram_group_id", "valor": ""
    }, {
        "chave": "horario_envio",     "valor": "08:00"
    }, {
        "chave": "tema_interface",    "valor": "dark"
    }, {
        "chave": "envio_automatico",  "valor": "true"
    }, {
        "chave": "modo_simulacao",    "valor": "false"
    }])

    membros_df = pd.DataFrame(columns=[
        "id", "nome_completo", "cargo", "sexo", "telegram_id",
        "data_nascimento", "ativo"
    ])

    parentes_df = pd.DataFrame(columns=[
        "id", "nome_completo", "tipo_parentesco", "sexo",
        "data_nascimento", "id_membro", "ativo"
    ])

    mensagens_df = pd.DataFrame(columns=[
        "id", "tipo_alvo", "id_alvo", "mensagem_personalizada"
    ])

    # 5 templates padrão — podem ser editados pela interface
    templates_df = pd.DataFrame([
        {"id": "1", "nome": "Formal/Institucional",  "ativo": "true", "ordem": "1",
         "sexo_alvo": "", "tipo_alvo": "",
         "texto": (
             "Hoje o [NOME_DA_LOJA] brilha mais forte para nossa [TRATAMENTO] [NOME_DESTINATARIO]. "
             "Que sua jornada seja repleta de luz e sabedoria. "
             "Fraternalmente, família do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]"
         )},
        {"id": "2", "nome": "Alegre/Descontraído",   "ativo": "true", "ordem": "2",
         "sexo_alvo": "", "tipo_alvo": "",
         "texto": (
             "🎉 Dia de festa! Parabéns para [TRATAMENTO] [NOME_DESTINATARIO]! "
             "Desejamos saúde, paz e muitos anos de vida. "
             "Um forte abraço fraternal do [NOME_DA_LOJA]!"
         )},
        {"id": "3", "nome": "Filosófico",            "ativo": "true", "ordem": "3",
         "sexo_alvo": "", "tipo_alvo": "",
         "texto": (
             "✨ Que a caminhada de [NOME_DESTINATARIO] seja guiada pela luz da verdade e do amor. "
             "Nossas mais sinceras felicitações à família do [TRATAMENTO_MEMBRO] [NOME_MEMBRO] "
             "nesta data especial."
         )},
        {"id": "4", "nome": "Curto/Objetivo",        "ativo": "true", "ordem": "4",
         "sexo_alvo": "", "tipo_alvo": "",
         "texto": (
             "📅 [NOME_DESTINATARIO], hoje é seu dia! "
             "Nossas felicitações e votos de alegria. "
             "Ass: [NOME_DA_LOJA]"
         )},
        {"id": "5", "nome": "Poético/Simbólico",     "ativo": "true", "ordem": "5",
         "sexo_alvo": "", "tipo_alvo": "",
         "texto": (
             "🌅 Como o sol que nasce todos os dias, que sua vida se renove em alegria. "
             "Parabéns, [TRATAMENTO] [NOME_DESTINATARIO]! "
             "Fraternal abraço do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]"
         )},
    ])

    _salvar_excel({
        SHEET_CONFIG:    config_df,
        SHEET_MEMBROS:   membros_df,
        SHEET_PARENTES:  parentes_df,
        SHEET_MENSAGENS: mensagens_df,
        SHEET_TEMPLATES: templates_df,
    })

    log.info("Banco de dados criado com sucesso.")


def _garantir_estrutura() -> None:
    """Garante que colunas obrigatórias existam (migração simples)."""
    try:
        sheets = _ler_excel()

        colunas_membros = [
            "id", "nome_completo", "cargo", "sexo", "telegram_id",
            "data_nascimento", "ativo"
        ]
        for col in colunas_membros:
            if col not in sheets[SHEET_MEMBROS].columns:
                sheets[SHEET_MEMBROS][col] = ""

        colunas_parentes = [
            "id", "nome_completo", "tipo_parentesco", "sexo",
            "data_nascimento", "id_membro", "ativo"
        ]
        for col in colunas_parentes:
            if col not in sheets[SHEET_PARENTES].columns:
                sheets[SHEET_PARENTES][col] = ""

        # Migração: cria planilha templates se não existir no banco antigo
        df_t = sheets.get(SHEET_TEMPLATES, pd.DataFrame())
        if df_t.empty or "texto" not in df_t.columns:
            log.info("Migrando: criando planilha 'templates' com defaults.")
            sheets[SHEET_TEMPLATES] = pd.DataFrame([
                {"id": "1", "nome": "Formal/Institucional", "ativo": "true", "ordem": "1",
                 "texto": ("Hoje o [NOME_DA_LOJA] brilha mais forte para nossa [TRATAMENTO] "
                           "[NOME_DESTINATARIO]. Que sua jornada seja repleta de luz e sabedoria. "
                           "Fraternalmente, família do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]")},
                {"id": "2", "nome": "Alegre/Descontraído",  "ativo": "true", "ordem": "2",
                 "texto": ("🎉 Dia de festa! Parabéns para [TRATAMENTO] [NOME_DESTINATARIO]! "
                           "Desejamos saúde, paz e muitos anos de vida. "
                           "Um forte abraço fraternal do [NOME_DA_LOJA]!")},
                {"id": "3", "nome": "Filosófico",           "ativo": "true", "ordem": "3",
                 "texto": ("✨ Que a caminhada de [NOME_DESTINATARIO] seja guiada pela luz da "
                           "verdade e do amor. Nossas mais sinceras felicitações à família do "
                           "[TRATAMENTO_MEMBRO] [NOME_MEMBRO] nesta data especial.")},
                {"id": "4", "nome": "Curto/Objetivo",       "ativo": "true", "ordem": "4",
                 "texto": ("📅 [NOME_DESTINATARIO], hoje é seu dia! "
                           "Nossas felicitações e votos de alegria. Ass: [NOME_DA_LOJA]")},
                {"id": "5", "nome": "Poético/Simbólico",    "ativo": "true", "ordem": "5",
                 "texto": ("🌅 Como o sol que nasce todos os dias, que sua vida se renove em "
                           "alegria. Parabéns, [TRATAMENTO] [NOME_DESTINATARIO]! "
                           "Fraternal abraço do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]")},
            ])
            # Migração de colunas novas em bancos existentes
            for nova_col in ("sexo_alvo", "tipo_alvo"):
                if nova_col not in sheets[SHEET_TEMPLATES].columns:
                    sheets[SHEET_TEMPLATES][nova_col] = ""
                    log.info(f"Coluna '{nova_col}' adicionada à planilha templates.")
        else:
            # Banco existente: garante novas colunas se ainda não tiver
            for nova_col in ("sexo_alvo", "tipo_alvo"):
                if nova_col not in df_t.columns:
                    sheets[SHEET_TEMPLATES][nova_col] = ""
                    log.info(f"Coluna '{nova_col}' adicionada à planilha templates (migração).")                    

        _salvar_excel(sheets)
    except Exception as e:
        log.warning(f"Não foi possível garantir estrutura: {e}")


# ---------------------------------------------------------------------------
# Configurações
# ---------------------------------------------------------------------------

#def obter_config() -> dict[str, str]:
#    """Retorna dicionário com todas as configurações."""
#    try:
#        sheets = _ler_excel()
#        df = sheets[SHEET_CONFIG]
#        if df.empty or "chave" not in df.columns:
#            return {}
#        return dict(zip(df["chave"].astype(str), df["valor"].astype(str)))
#    except Exception as e:
#        log.error(f"Erro ao obter configurações: {e}")
#        return {}
#

def obter_config() -> dict[str, str]:
    """
    Retorna dicionário com todas as configurações.
    Trata NaN, dict e outros tipos corretamente.
    """
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_CONFIG]
        
        if df.empty or "chave" not in df.columns:
            log.warning("Planilha de configurações vazia ou sem coluna 'chave'")
            return {}
        
        config_dict = {}
        
        for _, row in df.iterrows():
            chave = row.get("chave")
            valor = row.get("valor")
            
            # Pula linhas sem chave
            if pd.isna(chave) or chave is None:
                continue
                
            chave_str = str(chave).strip()
            
            # Limpa o valor usando a função auxiliar
            valor_str = _limpar_valor_excel(valor)
            
            config_dict[chave_str] = valor_str
        
        log.debug(f"Configurações carregadas: {len(config_dict)} itens")
        
        # Log específico para os valores críticos
        token = config_dict.get("telegram_bot_token", "")
        group_id = config_dict.get("telegram_group_id", "")
        log.info(f"Token: {'OK' if token else 'VAZIO'}, Group: '{group_id}' (tipo: {type(group_id).__name__})")
        
        return config_dict
        
    except Exception as e:
        log.error(f"Erro ao obter configurações: {e}")
        return {}
    
    
#def salvar_config(configs: dict[str, str]) -> bool:
#    """
#    Atualiza ou insere valores de configuração.
#    configs = {"chave": "valor", ...}
#    """
#    try:
#        sheets = _ler_excel()
#        df = sheets[SHEET_CONFIG]
#
#        for chave, valor in configs.items():
#            mask = df["chave"] == chave
#            if mask.any():
#                df.loc[mask, "valor"] = str(valor)
#            else:
#                nova_linha = pd.DataFrame([{"chave": chave, "valor": str(valor)}])
#                df = pd.concat([df, nova_linha], ignore_index=True)
#
#        sheets[SHEET_CONFIG] = df
#        _salvar_excel(sheets)
#        log.info(f"Configurações salvas: {list(configs.keys())}")
#        return True
#    except Exception as e:
#        log.error(f"Erro ao salvar configurações: {e}")
#        return False

def salvar_config(configs: dict[str, str]) -> bool:
    """
    Atualiza ou insere valores de configuração.
    Garante que não salve valores 'nan' como string.
    """
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_CONFIG]
        
        # Se df estiver vazio, cria a estrutura
        if df.empty:
            df = pd.DataFrame(columns=["chave", "valor"])
        
        for chave, valor in configs.items():
            # Limpa o valor
            if valor is None or pd.isna(valor):
                valor_limpo = ""
            else:
                valor_limpo = str(valor).strip()
                # Se for 'nan', vira vazia
                if valor_limpo.lower() == 'nan':
                    valor_limpo = ""
            
            # Busca se a chave já existe
            mask = df["chave"].astype(str) == str(chave)
            
            if mask.any():
                df.loc[mask, "valor"] = valor_limpo
            else:
                nova_linha = pd.DataFrame([{"chave": str(chave), "valor": valor_limpo}])
                df = pd.concat([df, nova_linha], ignore_index=True)
        
        sheets[SHEET_CONFIG] = df
        _salvar_excel(sheets)
        log.info(f"Configurações salvas: {list(configs.keys())}")
        return True
        
    except Exception as e:
        log.error(f"Erro ao salvar configurações: {e}")
        return False
    
    
def diagnosticar_configuracoes():
    """Função para debug - mostra o que está sendo lido."""
    print("\n" + "="*50)
    print("DIAGNÓSTICO DE CONFIGURAÇÕES")
    print("="*50)
    
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_CONFIG]
        
        print(f"\nArquivo: {EXCEL_PATH}")
        print(f"Existe? {EXCEL_PATH.exists()}")
        print(f"Planilha config tem {len(df)} linhas")
        
        print("\nConteúdo BRUTO do Excel:")
        for _, row in df.iterrows():
            chave = row.get("chave")
            valor = row.get("valor")
            print(f"  {chave} = '{valor}' (type: {type(valor).__name__}, is_na: {pd.isna(valor)})")
        
        print("\nConteúdo PROCESSADO (obter_config):")
        config = obter_config()
        for k, v in config.items():
            print(f"  {k} = '{v}' (len: {len(v)})")
            
        print("\nVERIFICAÇÕES CRÍTICAS:")
        token = config.get("telegram_bot_token", "")
        group = config.get("telegram_group_id", "")
        print(f"  Token: {'OK' if token else 'VAZIO'} (valor: '{token[:20] if token else ''}...')")
        print(f"  Group ID: {'OK' if group else 'VAZIO'} (valor: '{group}')")
        
    except Exception as e:
        print(f"Erro no diagnóstico: {e}")

 

# ---------------------------------------------------------------------------
# Membros
# ---------------------------------------------------------------------------

def listar_membros(apenas_ativos: bool = False) -> list[dict]:
    """Retorna lista de membros como lista de dicionários."""
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_MEMBROS]
        if df.empty:
            return []
        if apenas_ativos:
            df = df[df["ativo"].str.lower() == "true"]
        return df.to_dict("records")
    except Exception as e:
        log.error(f"Erro ao listar membros: {e}")
        return []


def obter_membro(id_membro: str) -> Optional[dict]:
    """Retorna dados de um membro pelo ID."""
    membros = listar_membros()
    for m in membros:
        if str(m.get("id")) == str(id_membro):
            return m
    return None


def adicionar_membro(dados: dict) -> bool:
    """
    Adiciona novo membro.
    dados deve conter: nome_completo, cargo, sexo, telegram_id, data_nascimento, ativo
    """
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_MEMBROS]

        # Gera novo ID
        novo_id = _proximo_id(df)
        dados["id"] = str(novo_id)
        dados.setdefault("ativo", "true")

        nova_linha = pd.DataFrame([dados])
        df = pd.concat([df, nova_linha], ignore_index=True)
        sheets[SHEET_MEMBROS] = df
        _salvar_excel(sheets)

        log.info(f"Membro adicionado: ID={novo_id} Nome={dados.get('nome_completo')}")
        return True
    except Exception as e:
        log.error(f"Erro ao adicionar membro: {e}")
        return False


def editar_membro(id_membro: str, dados: dict) -> bool:
    """Atualiza dados de um membro existente."""
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_MEMBROS]

        mask = df["id"].astype(str) == str(id_membro)
        if not mask.any():
            log.warning(f"Membro ID={id_membro} não encontrado para edição.")
            return False

        for col, val in dados.items():
            if col in df.columns:
                df.loc[mask, col] = str(val)

        sheets[SHEET_MEMBROS] = df
        _salvar_excel(sheets)
        log.info(f"Membro ID={id_membro} atualizado.")
        return True
    except Exception as e:
        log.error(f"Erro ao editar membro: {e}")
        return False


def excluir_membro(id_membro: str) -> bool:
    """Remove membro e seus parentes vinculados."""
    try:
        sheets = _ler_excel()

        # Remove o membro
        df_m = sheets[SHEET_MEMBROS]
        sheets[SHEET_MEMBROS] = df_m[df_m["id"].astype(str) != str(id_membro)]

        # Remove parentes vinculados
        df_p = sheets[SHEET_PARENTES]
        sheets[SHEET_PARENTES] = df_p[df_p["id_membro"].astype(str) != str(id_membro)]

        _salvar_excel(sheets)
        log.info(f"Membro ID={id_membro} e seus parentes removidos.")
        return True
    except Exception as e:
        log.error(f"Erro ao excluir membro: {e}")
        return False


# ---------------------------------------------------------------------------
# Parentes
# ---------------------------------------------------------------------------

def listar_parentes(id_membro: Optional[str] = None, apenas_ativos: bool = False) -> list[dict]:
    """Retorna lista de parentes, opcionalmente filtrada por membro."""
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_PARENTES]
        if df.empty:
            return []
        if id_membro:
            df = df[df["id_membro"].astype(str) == str(id_membro)]
        if apenas_ativos:
            df = df[df["ativo"].str.lower() == "true"]
        return df.to_dict("records")
    except Exception as e:
        log.error(f"Erro ao listar parentes: {e}")
        return []


def adicionar_parente(dados: dict) -> bool:
    """
    Adiciona novo parente.
    dados deve conter: nome_completo, tipo_parentesco, sexo, data_nascimento, id_membro, ativo
    """
    try:
        # Valida que o membro existe
        if not obter_membro(dados.get("id_membro", "")):
            log.error(f"Parente não pode ser cadastrado: membro ID={dados.get('id_membro')} não existe.")
            return False

        sheets = _ler_excel()
        df = sheets[SHEET_PARENTES]

        novo_id = _proximo_id(df)
        dados["id"] = str(novo_id)
        dados.setdefault("ativo", "true")

        nova_linha = pd.DataFrame([dados])
        df = pd.concat([df, nova_linha], ignore_index=True)
        sheets[SHEET_PARENTES] = df
        _salvar_excel(sheets)

        log.info(f"Parente adicionado: ID={novo_id} Nome={dados.get('nome_completo')}")
        return True
    except Exception as e:
        log.error(f"Erro ao adicionar parente: {e}")
        return False


def editar_parente(id_parente: str, dados: dict) -> bool:
    """Atualiza dados de um parente existente."""
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_PARENTES]

        mask = df["id"].astype(str) == str(id_parente)
        if not mask.any():
            log.warning(f"Parente ID={id_parente} não encontrado para edição.")
            return False

        for col, val in dados.items():
            if col in df.columns:
                df.loc[mask, col] = str(val)

        sheets[SHEET_PARENTES] = df
        _salvar_excel(sheets)
        log.info(f"Parente ID={id_parente} atualizado.")
        return True
    except Exception as e:
        log.error(f"Erro ao editar parente: {e}")
        return False


def excluir_parente(id_parente: str) -> bool:
    """Remove um parente pelo ID."""
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_PARENTES]
        sheets[SHEET_PARENTES] = df[df["id"].astype(str) != str(id_parente)]
        _salvar_excel(sheets)
        log.info(f"Parente ID={id_parente} removido.")
        return True
    except Exception as e:
        log.error(f"Erro ao excluir parente: {e}")
        return False


# ---------------------------------------------------------------------------
# Mensagens personalizadas
# ---------------------------------------------------------------------------

def obter_mensagem_personalizada(tipo_alvo: str, id_alvo: str) -> Optional[str]:
    """
    Retorna mensagem personalizada para membro ou parente, se existir.
    tipo_alvo: 'membro' ou 'parente'
    """
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_MENSAGENS]
        if df.empty:
            return None
        mask = (
            (df["tipo_alvo"].astype(str) == tipo_alvo) &
            (df["id_alvo"].astype(str) == str(id_alvo))
        )
        resultado = df[mask]
        if not resultado.empty:
            return str(resultado.iloc[0]["mensagem_personalizada"])
        return None
    except Exception as e:
        log.error(f"Erro ao obter mensagem personalizada: {e}")
        return None


def salvar_mensagem_personalizada(tipo_alvo: str, id_alvo: str, mensagem: str) -> bool:
    """Salva ou atualiza mensagem personalizada."""
    try:
        sheets = _ler_excel()
        df = sheets[SHEET_MENSAGENS]

        mask = (
            (df["tipo_alvo"].astype(str) == tipo_alvo) &
            (df["id_alvo"].astype(str) == str(id_alvo))
        )

        if mask.any():
            df.loc[mask, "mensagem_personalizada"] = mensagem
        else:
            novo_id = _proximo_id(df)
            nova_linha = pd.DataFrame([{
                "id": str(novo_id),
                "tipo_alvo": tipo_alvo,
                "id_alvo": str(id_alvo),
                "mensagem_personalizada": mensagem
            }])
            df = pd.concat([df, nova_linha], ignore_index=True)

        sheets[SHEET_MENSAGENS] = df
        _salvar_excel(sheets)
        log.info(f"Mensagem personalizada salva: {tipo_alvo} ID={id_alvo}")
        return True
    except Exception as e:
        log.error(f"Erro ao salvar mensagem personalizada: {e}")
        return False


# ---------------------------------------------------------------------------
# Aniversariantes do dia
# ---------------------------------------------------------------------------

def obter_aniversariantes_hoje() -> list[dict]:
    """
    Retorna lista de membros e parentes ativos cujo aniversário é hoje (DD/MM).
    Cada item tem: tipo ('membro'/'parente'), dados do aniversariante, e dados do membro.
    """
    hoje = date.today()
    hoje_str = f"{hoje.day:02d}/{hoje.month:02d}"
    aniversariantes = []

    # Verifica membros
    membros = listar_membros(apenas_ativos=True)
    for m in membros:
        dn = str(m.get("data_nascimento", "")).strip()
        if dn.startswith(hoje_str):  # DD/MM ou DD/MM/AAAA
            aniversariantes.append({
                "tipo": "membro",
                "destinatario": m,
                "membro": m,
            })

    # Verifica parentes
    parentes = listar_parentes(apenas_ativos=True)
    for p in parentes:
        dn = str(p.get("data_nascimento", "")).strip()
        if dn.startswith(hoje_str):
            membro = obter_membro(p.get("id_membro", ""))
            if membro:
                aniversariantes.append({
                    "tipo": "parente",
                    "destinatario": p,
                    "membro": membro,
                })

    log.info(f"Aniversariantes de hoje ({hoje_str}): {len(aniversariantes)} encontrados.")
    return aniversariantes


def obter_proximos_aniversarios(dias: int = 30) -> list[dict]:
    """Retorna aniversariantes nos próximos N dias (para o dashboard)."""
    hoje = date.today()
    proximos = []

    def _dias_ate_aniversario(dn_str: str) -> int:
        """Calcula quantos dias faltam para o próximo aniversário."""
        try:
            partes = dn_str.strip().split("/")
            dia, mes = int(partes[0]), int(partes[1])
            proximo = date(hoje.year, mes, dia)
            if proximo < hoje:
                proximo = date(hoje.year + 1, mes, dia)
            return (proximo - hoje).days
        except Exception:
            return 999

    membros = listar_membros(apenas_ativos=True)
    for m in membros:
        dn = str(m.get("data_nascimento", "")).strip()
        if not dn:
            continue
        faltam = _dias_ate_aniversario(dn)
        if faltam <= dias:
            proximos.append({
                "tipo": "membro",
                "nome": m.get("nome_completo", ""),
                "data": dn[:5],
                "faltam_dias": faltam,
                "membro_nome": m.get("nome_completo", ""),
            })

    parentes = listar_parentes(apenas_ativos=True)
    for p in parentes:
        dn = str(p.get("data_nascimento", "")).strip()
        if not dn:
            continue
        faltam = _dias_ate_aniversario(dn)
        if faltam <= dias:
            membro = obter_membro(p.get("id_membro", ""))
            proximos.append({
                "tipo": "parente",
                "nome": p.get("nome_completo", ""),
                "data": dn[:5],
                "faltam_dias": faltam,
                "membro_nome": membro.get("nome_completo", "") if membro else "?",
            })

    proximos.sort(key=lambda x: x["faltam_dias"])
    return proximos


# ---------------------------------------------------------------------------
# Logs de envio
# ---------------------------------------------------------------------------

LOG_ENVIOS_PATH = Path("database") / "log_envios.csv"


def registrar_log_envio(destinatario: str, mensagem: str, status: str, detalhes: str = "") -> None:
    """Registra um envio de mensagem no log CSV."""
    try:
        LOG_ENVIOS_PATH.parent.mkdir(parents=True, exist_ok=True)
        nova_linha = pd.DataFrame([{
            "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "destinatario": destinatario,
            "mensagem": mensagem[:100],
            "status": status,
            "detalhes": detalhes
        }])

        if LOG_ENVIOS_PATH.exists():
            df = pd.read_csv(LOG_ENVIOS_PATH, dtype=str)
            df = pd.concat([df, nova_linha], ignore_index=True)
        else:
            df = nova_linha

        df.to_csv(LOG_ENVIOS_PATH, index=False, encoding="utf-8")
    except Exception as e:
        log.error(f"Erro ao registrar log de envio: {e}")


def listar_logs_envio() -> list[dict]:
    """Retorna histórico de envios."""
    try:
        if not LOG_ENVIOS_PATH.exists():
            return []
        df = pd.read_csv(LOG_ENVIOS_PATH, dtype=str)
        return df.fillna("").to_dict("records")
    except Exception as e:
        log.error(f"Erro ao listar logs: {e}")
        return []

def limpar_logs() -> bool:
    """Limpa o arquivo de logs, removendo todas as entradas."""
    try:
        if LOG_ENVIOS_PATH.exists():
            LOG_ENVIOS_PATH.unlink()
            log.info("Logs limpos com sucesso.")
        return True
    except Exception as e:
        log.error(f"Erro ao limpar logs: {e}")
        return False

def exportar_logs_csv(destino: str) -> bool:
    """Copia o arquivo de logs para um destino especificado pelo usuário."""
    try:
        if not LOG_ENVIOS_PATH.exists():
            return False
        shutil.copy(LOG_ENVIOS_PATH, destino)
        log.info(f"Logs exportados para: {destino}")
        return True
    except Exception as e:
        log.error(f"Erro ao exportar logs: {e}")
        return False


# ---------------------------------------------------------------------------
# Backup
# ---------------------------------------------------------------------------

def fazer_backup() -> bool:
    """Cria cópia do Excel com timestamp no diretório de backups."""
    try:
        if not EXCEL_PATH.exists():
            return False
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        destino = BACKUP_DIR / f"fraterlink_backup_{timestamp}.xlsx"
        shutil.copy(EXCEL_PATH, destino)
        log.info(f"Backup criado: {destino}")
        return True
    except Exception as e:
        log.error(f"Erro ao criar backup: {e}")
        return False


# ---------------------------------------------------------------------------
# Utilitários
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# Templates de mensagem (v3)
# ---------------------------------------------------------------------------

def listar_templates(apenas_ativos: bool = False) -> list[dict]:
    """
    Retorna lista de templates ordenada pelo campo 'ordem'.
    Se apenas_ativos=True, filtra somente os que têm ativo='true'.
    """
    try:
        sheets = _ler_excel()
        df = sheets.get(SHEET_TEMPLATES, pd.DataFrame())
        if df.empty:
            return []
        if apenas_ativos:
            df = df[df["ativo"].astype(str).str.lower() == "true"]
        # Ordena pelo campo 'ordem' (numérico)
        if "ordem" in df.columns:
            df = df.copy()
            df["_ord"] = pd.to_numeric(df["ordem"], errors="coerce").fillna(99)
            df = df.sort_values("_ord").drop(columns=["_ord"])
        return df.fillna("").to_dict("records")
    except Exception as e:
        log.error(f"Erro ao listar templates: {e}")
        return []


def obter_template(id_template: str) -> Optional[dict]:
    """Retorna um template pelo ID."""
    for t in listar_templates():
        if str(t.get("id")) == str(id_template):
            return t
    return None


def adicionar_template(dados: dict) -> bool:
    """
    Cria novo template.
    dados: nome (str), texto (str), ativo (str 'true'/'false'), ordem (str)
    """
    try:
        sheets = _ler_excel()
        df = sheets.get(SHEET_TEMPLATES, pd.DataFrame())
        novo_id = _proximo_id(df)
        # Calcula ordem automaticamente se não fornecida
        if not dados.get("ordem") and not df.empty and "ordem" in df.columns:
            ordens = pd.to_numeric(df["ordem"], errors="coerce").dropna()
            dados["ordem"] = str(int(ordens.max()) + 1) if not ordens.empty else "1"
        dados["id"] = str(novo_id)
        dados.setdefault("ativo", "true")
        dados.setdefault("ordem", "99")
        df = pd.concat([df, pd.DataFrame([dados])], ignore_index=True)
        sheets[SHEET_TEMPLATES] = df
        _salvar_excel(sheets)
        log.info(f"Template adicionado: ID={novo_id} nome='{dados.get('nome')}'")
        return True
    except Exception as e:
        log.error(f"Erro ao adicionar template: {e}")
        return False


def editar_template(id_template: str, dados: dict) -> bool:
    """Atualiza campos de um template existente."""
    try:
        sheets = _ler_excel()
        df = sheets.get(SHEET_TEMPLATES, pd.DataFrame())
        mask = df["id"].astype(str) == str(id_template)
        if not mask.any():
            log.warning(f"Template ID={id_template} não encontrado.")
            return False
        for col, val in dados.items():
            if col in df.columns:
                df.loc[mask, col] = str(val)
        sheets[SHEET_TEMPLATES] = df
        _salvar_excel(sheets)
        log.info(f"Template ID={id_template} atualizado.")
        return True
    except Exception as e:
        log.error(f"Erro ao editar template: {e}")
        return False


def excluir_template(id_template: str) -> bool:
    """Remove template. Exige que reste ao menos 1 template ativo."""
    try:
        sheets = _ler_excel()
        df = sheets.get(SHEET_TEMPLATES, pd.DataFrame())
        restantes = df[df["id"].astype(str) != str(id_template)]
        ativos_restantes = restantes[restantes["ativo"].astype(str).str.lower() == "true"]
        if ativos_restantes.empty:
            log.warning("Exclusão cancelada: deve restar ao menos 1 template ativo.")
            return False
        sheets[SHEET_TEMPLATES] = restantes
        _salvar_excel(sheets)
        log.info(f"Template ID={id_template} removido.")
        return True
    except Exception as e:
        log.error(f"Erro ao excluir template: {e}")
        return False


def exportar_templates_json(caminho: str) -> bool:
    """
    Exporta todos os templates para um arquivo .json.
    Útil para backup e compartilhamento entre lojas.
    """
    import json
    try:
        templates = listar_templates()
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump({"fraterlink_templates": templates}, f,
                      ensure_ascii=False, indent=2)
        log.info(f"Templates exportados para: {caminho}")
        return True
    except Exception as e:
        log.error(f"Erro ao exportar templates: {e}")
        return False


def importar_templates_json(caminho: str, substituir: bool = False) -> tuple[bool, str]:
    """
    Importa templates de um arquivo .json.
    substituir=True: apaga todos os existentes antes de importar.
    substituir=False: adiciona como novos (preserva existentes).
    Retorna (sucesso, mensagem).
    """
    import json
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)

        templates = dados.get("fraterlink_templates", [])
        if not templates:
            return False, "Arquivo não contém templates válidos."

        if substituir:
            # Limpa e reimporta
            sheets = _ler_excel()
            df_novo = pd.DataFrame(templates).fillna("")
            # Reinicia IDs sequencialmente
            df_novo["id"] = [str(i + 1) for i in range(len(df_novo))]
            sheets[SHEET_TEMPLATES] = df_novo
            _salvar_excel(sheets)
        else:
            # Adiciona cada template como novo (novos IDs)
            for t in templates:
                t.pop("id", None)  # remove ID antigo — será gerado novo
                adicionar_template(t)

        msg = f"{len(templates)} template(s) importado(s) com sucesso."
        log.info(msg)
        return True, msg
    except json.JSONDecodeError:
        return False, "Arquivo JSON inválido."
    except Exception as e:
        log.error(f"Erro ao importar templates: {e}")
        return False, str(e)


def _proximo_id(df: pd.DataFrame) -> int:
    """Gera o próximo ID inteiro disponível."""
    if df.empty or "id" not in df.columns:
        return 1
    try:
        ids = pd.to_numeric(df["id"], errors="coerce").dropna()
        return int(ids.max()) + 1 if not ids.empty else 1
    except Exception:
        return 1


def validar_data_nascimento(data_str: str) -> bool:
    """
    Valida se a string é uma data de nascimento no formato DD/MM ou DD/MM/AAAA.
    Retorna True se válida.
    """
    data_str = data_str.strip()
    for fmt in ("%d/%m", "%d/%m/%Y"):
        try:
            datetime.strptime(data_str, fmt)
            return True
        except ValueError:
            continue
    return False
