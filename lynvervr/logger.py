"""
Lynvervr logger
"""

import logging
import sys

VIP = "Lynvervr"


def get_logger(isim: str = "lynvervr", seviye: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(isim)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            f"[%(asctime)s] [{VIP}] %(levelname)s: %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(seviye)
    return logger


log = get_logger()