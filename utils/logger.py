# utils/logger.py
# Sistema de logging centralizado para o FraterLink

import logging
import os
from datetime import datetime
from pathlib import Path


def setup_logger(name: str = "fraterlink") -> logging.Logger:
    """
    Configura e retorna o logger principal da aplicação.
    Salva logs em arquivo app.log e também exibe no console.
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Evita duplicar handlers se já foi configurado
    if logger.handlers:
        return logger

    # Formato das mensagens de log
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%d/%m/%Y %H:%M:%S"
    )

    # Handler para arquivo
    log_path = Path("app.log")
    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Handler para console
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


# Logger global para uso em outros módulos
log = setup_logger()
