"""Structured logging configuration for the vector platform client.

Provides a single :func:`configure_logging` entry point that installs a
key-value structured formatter on the root logger. The format is intentionally
plain-text-with-context so it is readable in a terminal yet trivially parseable
by log shippers.
"""

from __future__ import annotations

import logging
import sys

_CONFIGURED = False


class _KeyValueFormatter(logging.Formatter):
    """Render log records as ``ts level logger msg key=value`` lines."""

    def format(self, record: logging.LogRecord) -> str:
        base = (
            f"{self.formatTime(record, '%Y-%m-%dT%H:%M:%S%z')} "
            f"{record.levelname:<7} {record.name} {record.getMessage()}"
        )
        extras = {
            k: v
            for k, v in record.__dict__.items()
            if k not in logging.makeLogRecord({}).__dict__ and k != "message"
        }
        if extras:
            kv = " ".join(f"{k}={v}" for k, v in extras.items())
            base = f"{base} {kv}"
        if record.exc_info:
            base = f"{base}\n{self.formatException(record.exc_info)}"
        return base


def configure_logging(level: str = "INFO") -> None:
    """Configure structured logging on the root logger.

    Args:
        level: Log level name (case-insensitive), e.g. ``"INFO"`` or ``"DEBUG"``.
    """

    global _CONFIGURED
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(_KeyValueFormatter())

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a named logger, configuring logging on first use."""

    if not _CONFIGURED:
        configure_logging()
    return logging.getLogger(name)
