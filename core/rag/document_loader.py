"""Document loading utilities for supported finance knowledge formats."""

from pathlib import Path

from langchain_community.document_loaders import Docx2txtLoader, PyPDFLoader, TextLoader
from langchain_core.documents import Document

from utils.exceptions import UnsupportedFileTypeError


class FinanceDocumentLoader:
    """Load documents from local paths into LangChain Document objects."""

    SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx"}

    def load_file(self, file_path: str | Path) -> list[Document]:
        """Load a single file and return parsed documents."""

        path = Path(file_path)
        suffix = path.suffix.lower()

        if suffix not in self.SUPPORTED_EXTENSIONS:
            raise UnsupportedFileTypeError(f"Unsupported file type: {suffix}")

        if suffix == ".pdf":
            return PyPDFLoader(str(path)).load()
        if suffix == ".docx":
            return Docx2txtLoader(str(path)).load()

        # .txt and .md are parsed as plain text for deterministic behavior.
        return TextLoader(str(path), encoding="utf-8").load()

    def load_files(self, file_paths: list[str | Path]) -> list[Document]:
        """Load and merge multiple files into one document list."""

        documents: list[Document] = []
        for file_path in file_paths:
            documents.extend(self.load_file(file_path))
        return documents
