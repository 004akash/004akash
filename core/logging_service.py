"""Security-conscious logging setup with rotation and secret redaction."""

from __future__ import annotations

import logging
import re
from logging.handlers import RotatingFileHandler
from pathlib import Path


class SecretRedactionFilter(logging.Filter):
    """Redact likely credentials before log records leave the process."""

    _patterns = [re.compile(r"(?i)(password|token|secret|authorization)\s*[=:]\s*[^\s,;]+")]

    def filter(self, record: logging.LogRecord) -> bool:
        """Remove sensitive key-value values while preserving safe diagnostic context."""
        message = record.getMessage()
        for pattern in self._patterns:
            message = pattern.sub(lambda match: f"{match.group(1)}=<redacted>", message)
        record.msg, record.args = message, ()
        return True


def configure_logging(level: str, directory: str) -> None:
    """Configure console and size-rotated file logs with secret filtering."""
    log_dir = Path(directory)
    log_dir.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
    redactor = SecretRedactionFilter()
    console = logging.StreamHandler()
    file_handler = RotatingFileHandler(log_dir / "guardian.log", maxBytes=10_000_000, backupCount=5, encoding="utf-8")
    for handler in (console, file_handler):
        handler.setFormatter(formatter)
        handler.addFilter(redactor)
    root = logging.getLogger()
    root.setLevel(level.upper())
    root.handlers.clear()
    root.addHandler(console)
    root.addHandler(file_handler)
