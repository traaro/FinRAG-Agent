"""File and configuration utility helpers."""

from pathlib import Path
from typing import Any

import yaml


def ensure_dir(path: str | Path) -> Path:
    """Create a directory if missing and return Path object."""

    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def read_text_file(path: str | Path) -> str:
    """Read UTF-8 text from file."""

    return Path(path).read_text(encoding="utf-8")


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load YAML into dictionary."""

    with Path(path).open("r", encoding="utf-8") as file:
        return yaml.safe_load(file) or {}
