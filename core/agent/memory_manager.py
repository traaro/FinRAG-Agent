"""Conversation memory manager for short and long memory scopes."""

from __future__ import annotations

import json
from pathlib import Path


class MemoryManager:
    """Store session chat history in-memory and persist snapshots to disk."""

    def __init__(self, memory_dir: str) -> None:
        self._memory_dir = Path(memory_dir)
        self._memory_dir.mkdir(parents=True, exist_ok=True)
        self._sessions: dict[str, list[dict[str, str]]] = {}

    def append(self, session_id: str, role: str, content: str) -> None:
        """Append one message to short-term memory."""

        self._sessions.setdefault(session_id, []).append({"role": role, "content": content})

    def get_recent(self, session_id: str, limit: int = 8) -> list[dict[str, str]]:
        """Get recent session messages for prompt context."""

        return self._sessions.get(session_id, [])[-limit:]

    def persist(self, session_id: str) -> Path:
        """Persist session memory to a JSON file as long-term memory."""

        path = self._memory_dir / f"{session_id}.json"
        payload = {"session_id": session_id, "messages": self._sessions.get(session_id, [])}
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path
