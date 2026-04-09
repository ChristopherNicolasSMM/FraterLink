# utils/message_templates.py
# Templates de mensagens de aniversário.
# Lê do banco de dados (planilha 'templates') e usa seleção com cascade por
# sexo_alvo e tipo_alvo. Fallback para templates hardcoded se banco indisponível.

from typing import Optional
from utils.logger import log

# Índice global para round-robin por "balde" de templates
_indices: dict[str, int] = {}

# Templates padrão — usados se o banco falhar completamente
_TEMPLATES_FALLBACK: list[str] = [
    ("Hoje o [NOME_DA_LOJA] brilha mais forte para nossa [TRATAMENTO] [NOME_DESTINATARIO]. "
     "Que sua jornada seja repleta de luz e sabedoria. "
     "Fraternalmente, família do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]"),
    ("🎉 Dia de festa! Parabéns para [TRATAMENTO] [NOME_DESTINATARIO]! "
     "Desejamos saúde, paz e muitos anos de vida. "
     "Um forte abraço fraternal do [NOME_DA_LOJA]!"),
    ("✨ Que a caminhada de [NOME_DESTINATARIO] seja guiada pela luz da verdade e do amor. "
     "Nossas mais sinceras felicitações à família do [TRATAMENTO_MEMBRO] [NOME_MEMBRO] "
     "nesta data especial."),
    ("📅 [NOME_DESTINATARIO], hoje é seu dia! "
     "Nossas felicitações e votos de alegria. Ass: [NOME_DA_LOJA]"),
    ("🌅 Como o sol que nasce todos os dias, que sua vida se renove em alegria. "
     "Parabéns, [TRATAMENTO] [NOME_DESTINATARIO]! "
     "Fraternal abraço do [TRATAMENTO_MEMBRO] [NOME_MEMBRO]"),
]


def _todos_templates_ativos() -> list[dict]:
    """Carrega todos os templates ativos do banco."""
    try:
        import database.excel_handler as db
        return db.listar_templates(apenas_ativos=True)
    except Exception as e:
        log.warning(f"Não foi possível carregar templates do banco: {e}")
        return []


def _filtrar_templates(
    registros: list[dict],
    sexo_alvo: str = "",
    tipo_alvo: str = "",
) -> list[str]:
    """
    Aplica a cascata de filtros e retorna lista de textos.

    Prioridade (do mais específico ao mais genérico):
      1. sexo_alvo == X  E  tipo_alvo == Y   (exato)
      2. sexo_alvo == X  E  tipo_alvo == ""  (só sexo)
      3. sexo_alvo == "" E  tipo_alvo == Y   (só tipo)
      4. sexo_alvo == "" E  tipo_alvo == ""  (genérico total)
      5. qualquer registro ativo              (último recurso)
    """
    sx = sexo_alvo.upper().strip()
    ta = tipo_alvo.lower().strip()

    def _textos(regs: list[dict]) -> list[str]:
        return [str(r.get("texto", "")).strip() for r in regs
                if str(r.get("texto", "")).strip()]

    def _col(r: dict, campo: str) -> str:
        return str(r.get(campo, "") or "").strip()

    # 1 — exato
    exatos = [r for r in registros
              if _col(r, "sexo_alvo").upper() == sx
              and _col(r, "tipo_alvo").lower() == ta]
    if exatos:
        return _textos(exatos)

    # 2 — só sexo (tipo vazio)
    if sx:
        so_sexo = [r for r in registros
                   if _col(r, "sexo_alvo").upper() == sx
                   and _col(r, "tipo_alvo") == ""]
        if so_sexo:
            return _textos(so_sexo)

    # 3 — só tipo (sexo vazio)
    if ta:
        so_tipo = [r for r in registros
                   if _col(r, "sexo_alvo") == ""
                   and _col(r, "tipo_alvo").lower() == ta]
        if so_tipo:
            return _textos(so_tipo)

    # 4 — genérico total (ambos vazios)
    genericos = [r for r in registros
                 if _col(r, "sexo_alvo") == ""
                 and _col(r, "tipo_alvo") == ""]
    if genericos:
        return _textos(genericos)

    # 5 — qualquer ativo
    return _textos(registros)


def obter_template_round_robin(
    sexo_alvo: str = "",
    tipo_alvo: str = "",
) -> str:
    """
    Retorna o próximo template em round-robin dentro do balde
    correspondente à combinação sexo_alvo + tipo_alvo.
    Cada combinação tem seu próprio índice independente.
    """
    global _indices
    chave = f"{sexo_alvo.upper()}|{tipo_alvo.lower()}"

    registros = _todos_templates_ativos()
    templates = _filtrar_templates(registros, sexo_alvo, tipo_alvo)

    if not templates:
        templates = _TEMPLATES_FALLBACK
        log.warning("Usando templates fallback hardcoded.")

    idx = _indices.get(chave, 0)
    template = templates[idx % len(templates)]
    _indices[chave] = idx + 1

    log.debug(f"Template [{chave}] idx={idx}: {template[:50]}...")
    return template


def substituir_marcadores(
    template: str,
    nome_loja: str,
    tratamento: str,
    nome_destinatario: str,
    tratamento_membro: str,
    nome_membro: str,
    cargo_membro: str = "",
    matchcode_cargo: str = "",
) -> str:
    """Substitui todos os marcadores [CAMPO] pelos valores reais."""
    return (
        template
        .replace("[NOME_DA_LOJA]",      nome_loja)
        .replace("[TRATAMENTO]",        tratamento)
        .replace("[NOME_DESTINATARIO]", nome_destinatario)
        .replace("[TRATAMENTO_MEMBRO]", tratamento_membro)
        .replace("[NOME_MEMBRO]",       nome_membro)
        .replace("[CARGO_MEMBRO]",      cargo_membro or tratamento_membro)
        .replace("[MATCHCODE_CARGO]",   matchcode_cargo or "")
    )


def gerar_mensagem_membro(
    nome_loja: str,
    nome_membro: str,
    sexo_membro: str,
    cargo_membro: str = "",
    matchcode_cargo: str = "",
) -> str:
    """Gera mensagem de aniversário para um MEMBRO."""
    from utils.relationship_handler import obter_tratamento_membro
    tratamento = obter_tratamento_membro(sexo_membro)
    # Busca template preferindo o especializado para este sexo+tipo
    template = obter_template_round_robin(
        sexo_alvo=sexo_membro,
        tipo_alvo="membro",
    )
    return substituir_marcadores(
        template, nome_loja, tratamento, nome_membro,
        tratamento, nome_membro, cargo_membro, matchcode_cargo,
    )


def gerar_mensagem_parente(
    nome_loja: str,
    nome_parente: str,
    tipo_parentesco: str,
    sexo_parente: str,
    nome_membro: str,
    sexo_membro: str,
    cargo_membro: str = "",
    matchcode_cargo: str = "",
) -> str:
    """Gera mensagem de aniversário para um PARENTE de membro."""
    from utils.relationship_handler import obter_tratamento, obter_tratamento_membro
    tratamento        = obter_tratamento(tipo_parentesco, sexo_parente, sexo_membro)
    tratamento_membro = obter_tratamento_membro(sexo_membro)
    # Busca template preferindo o especializado para o sexo do parente + tipo parente
    template = obter_template_round_robin(
        sexo_alvo=sexo_parente,
        tipo_alvo="parente",
    )
    return substituir_marcadores(
        template, nome_loja, tratamento, nome_parente,
        tratamento_membro, nome_membro, cargo_membro, matchcode_cargo,
    )


def preview_template(
    texto_template: str,
    nome_loja: str = "Loja Exemplo",
    sexo_alvo: str = "",
    tipo_alvo: str = "",
) -> str:
    """
    Gera um preview com valores fictícios adaptados ao sexo_alvo e tipo_alvo.
    Usado pelo editor visual de templates na interface.
    """
    # Escolhe valores fictícios coerentes com os filtros do template
    sx = sexo_alvo.upper()
    ta = tipo_alvo.lower()

    if ta == "membro":
        if sx == "F":
            tratamento = "Irmã"
            nome_dest  = "Maria Oliveira"
            trat_membro = "Irmã"
            nome_membro = "Maria Oliveira"
        else:
            tratamento  = "Irmão"
            nome_dest   = "João da Silva"
            trat_membro = "Irmão"
            nome_membro = "João da Silva"
    elif ta == "parente":
        if sx == "F":
            tratamento  = "cunhada"
            nome_dest   = "Ana Paula"
            trat_membro = "Irmão"
            nome_membro = "Carlos Silva"
        else:
            tratamento  = "sobrinho"
            nome_dest   = "Pedro Costa"
            trat_membro = "Irmão"
            nome_membro = "Carlos Silva"
    else:
        # Genérico
        tratamento  = "Irmão/ã"
        nome_dest   = "Fulano de Tal"
        trat_membro = "Irmão"
        nome_membro = "João da Silva"

    return substituir_marcadores(
        template=texto_template,
        nome_loja=nome_loja,
        tratamento=tratamento,
        nome_destinatario=nome_dest,
        tratamento_membro=trat_membro,
        nome_membro=nome_membro,
        cargo_membro="Venerável Mestre",
        matchcode_cargo="VM",
    )
    
    