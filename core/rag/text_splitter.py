"""Text splitting and preprocessing for retrieval quality."""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


class FinanceTextSplitter:
    """Chunk long finance text into retrieval-friendly segments."""

    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 120,
    ) -> None:
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=["\n\n", "\n", " ", ""],
        )

    def split_documents(self, documents: list[Document]) -> list[Document]:
        """Split documents while preserving metadata for attribution."""

        return self._splitter.split_documents(documents)
