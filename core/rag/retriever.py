"""Retriever strategies for RAG query execution."""

from langchain_core.documents import Document
from langchain_core.retrievers import BaseRetriever

from core.rag.vector_store import VectorStoreManager


class RetrieverFactory:
    """Build retrievers with pluggable strategies."""

    def __init__(self, vector_store_manager: VectorStoreManager) -> None:
        self._vector_store_manager = vector_store_manager

    def build(self, strategy: str = "similarity", top_k: int = 4) -> BaseRetriever:
        """Return a configured LangChain retriever."""

        strategy = strategy.lower()
        if strategy == "mmr":
            return self._vector_store_manager.store.as_retriever(
                search_type="mmr",
                search_kwargs={"k": top_k, "fetch_k": max(8, top_k * 2)},
            )

        return self._vector_store_manager.store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": top_k},
        )


def format_retrieved_docs(documents: list[Document]) -> str:
    """Format retrieved documents into a compact context block."""

    snippets: list[str] = []
    for index, doc in enumerate(documents, start=1):
        source = str(doc.metadata.get("source", "unknown"))
        page = doc.metadata.get("page")
        page_suffix = f" page={page}" if page is not None else ""
        snippets.append(
            f"[{index}] source={source}{page_suffix}\n{doc.page_content.strip()}"
        )
    return "\n\n".join(snippets)
