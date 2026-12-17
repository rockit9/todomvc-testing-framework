"""A single helper that writes each UI action to both the log file and Allure."""

from __future__ import annotations

import logging
from collections.abc import Iterator
from contextlib import contextmanager

import allure


@contextmanager
def step(logger: logging.Logger, title: str) -> Iterator[None]:
    """Log ``title`` and wrap the block in an Allure step of the same name.

    If the block raises, the failure is logged at ERROR level, so the log file
    shows exactly which action broke, and the exception is re-raised.
    """
    logger.info(title)
    with allure.step(title):
        try:
            yield
        except Exception as exc:
            logger.error("FAILED: %s -> %s: %s", title, type(exc).__name__, exc)
            raise
