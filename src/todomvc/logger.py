"""Logging setup built on the standard-library ``logging`` module.

Each test run gets its own log file (see ``conftest.py``). Framework code asks
for a logger with ``get_logger(__name__)`` and never configures handlers itself.
"""

from __future__ import annotations

import logging
from pathlib import Path

LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-28s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_ROOT_NAME = "todomvc"


def get_logger(name: str) -> logging.Logger:
    """Return a logger in the framework's ``todomvc`` namespace."""
    return logging.getLogger(f"{_ROOT_NAME}.{name}")


def setup_file_logging(log_file: Path, level: int = logging.INFO) -> logging.Handler:
    """Send every framework log record to ``log_file`` and return the handler.

    The handler goes on the framework's namespace logger rather than the root
    logger, so pytest's own log capture keeps working and third-party
    libraries don't add noise to the file.
    """
    log_file.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

    logger = logging.getLogger(_ROOT_NAME)
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    return handler


def teardown_file_logging(handler: logging.Handler) -> None:
    """Detach and close a handler created by ``setup_file_logging``."""
    logging.getLogger(_ROOT_NAME).removeHandler(handler)
    handler.close()
