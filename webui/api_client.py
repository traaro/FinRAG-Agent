"""HTTP client wrappers for Streamlit frontend."""

from collections.abc import Sequence
from io import BytesIO

import requests


class FinRAGApiClient:
    """Simple synchronous API client for Streamlit interaction."""

    def __init__(self, base_url: str) -> None:
        self._base_url = base_url.rstrip("/")

    def upload_documents(self, files: Sequence[BytesIO]) -> dict:
        """Upload files to backend ingestion endpoint."""

        payload = []
        for file in files:
            payload.append(
                (
                    "files",
                    (file.name, file.getvalue(), "application/octet-stream"),
                )
            )

        response = requests.post(
            f"{self._base_url}/v1/documents/upload",
            files=payload,
            timeout=120,
        )
        response.raise_for_status()
        return response.json()

    def ask(self, question: str, session_id: str) -> dict:
        """Call backend Q&A endpoint."""

        response = requests.post(
            f"{self._base_url}/v1/qa/ask",
            json={"question": question, "session_id": session_id},
            timeout=120,
        )
        response.raise_for_status()
        return response.json()
