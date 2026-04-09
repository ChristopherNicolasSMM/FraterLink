# utils/relationship_handler.py
# Tradutor inteligente de parentesco para tratamento fraternal/maçônico

from typing import Optional
from utils.logger import log


# Tabela de tradução: (tipo_parentesco, sexo_parente, sexo_membro) -> tratamento
# sexo_membro: 'M' = membro homem, 'F' = membro mulher
TABELA_TRATAMENTO: dict[tuple, str] = {
    # Filhos do membro
    ("filhos",  "M", "M"): "sobrinho",
    ("filhos",  "M", "F"): "sobrinho",
    ("filhos",  "F", "M"): "sobrinha",
    ("filhos",  "F", "F"): "sobrinha",

    # Esposo(a) do membro
    ("esposa", "F", "M"): "cunhada",
    ("esposa", "F", "F"): "cunhada",
    ("esposa", "M", "M"): "cunhado",
    ("esposa", "M", "F"): "cunhado",

    # Irmãos do membro
    ("irmao",  "M", "M"): "irmão",
    ("irmao",  "M", "F"): "irmão",
    ("irmao",  "F", "M"): "irmã",
    ("irmao",  "F", "F"): "irmã",

    # Pais do membro
    #("pai",    "M", "M"): "tio",
    #("pai",    "M", "F"): "tio",
    #("mae",    "F", "M"): "tia",
    #("mae",    "F", "F"): "tia",
}


def obter_tratamento(
    tipo_parentesco: str,
    sexo_parente: str,
    sexo_membro: str = "M"
) -> str:
    """
    Retorna o tratamento fraternal adequado com base no parentesco,
    sexo do parente e sexo do membro.

    Args:
        tipo_parentesco: 'filho', 'esposa', 'irmao', 'pai', 'mae'
        sexo_parente: 'M' ou 'F'
        sexo_membro: 'M' ou 'F' (padrão 'M')

    Returns:
        String com o tratamento (ex: 'sobrinha', 'cunhada', 'irmão')
    """
    chave = (
        tipo_parentesco.lower().strip(),
        sexo_parente.upper().strip(),
        sexo_membro.upper().strip()
    )

    tratamento = TABELA_TRATAMENTO.get(chave)

    if tratamento is None:
        log.warning(
            f"Tratamento não encontrado para: parentesco={tipo_parentesco}, "
            f"sexo_parente={sexo_parente}, sexo_membro={sexo_membro}. "
            f"Usando 'familiar' como fallback."
        )
        return "familiar"

    return tratamento


def obter_tratamento_membro(sexo_membro: str) -> str:
    """
    Retorna o tratamento do próprio membro.
    'M' -> 'Irmão' | 'F' -> 'Irmã'
    """
    if sexo_membro.upper() == "F":
        return "Irmã"
    return "Irmão"
