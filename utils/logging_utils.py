"""Logging configuration helpers."""

import logging


def setup_logging(level: int = logging.INFO) -> None:
    """Configure root logger for consistent project-wide logs."""

    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def get_logger(name: str) -> logging.Logger:
    """Get a named logger."""

    return logging.getLogger(name)
