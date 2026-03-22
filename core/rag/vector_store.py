"""Chroma vector store manager for local retrieval persistence."""

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


class VectorStoreManager:
    """Wrap Chroma operations behind a stable interface."""

    def __init__(self, persist_directory: str, embedding_function: Embeddings) -> None:
        self._persist_directory = persist_directory
        self._embedding_function = embedding_function
        self._collection_name = "finrag_knowledge_base"
        self._store = Chroma(
            collection_name=self._collection_name,
            persist_directory=self._persist_directory,
            embedding_function=self._embedding_function,
        )

    @property
    def store(self) -> Chroma:
        """Expose internal Chroma instance for advanced operations."""

        return self._store

    def add_documents(self, documents: list[Document]) -> int:
        """Insert chunked documents into Chroma and return count."""

        if not documents:
            return 0
        self._store.add_documents(documents)
        return len(documents)

    def similarity_search(self, query: str, k: int = 4) -> list[Document]:
        """Run a basic cosine similarity search."""

        return self._store.similarity_search(query, k=k)
