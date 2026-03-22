"""Dependency container for API runtime services."""

from functools import lru_cache
from pathlib import Path

from core.agent.agent_executor import AgentExecutor
from core.agent.memory_manager import MemoryManager
from core.agent.planner import TaskPlanner
from core.agent.tool_caller import ToolCaller
from core.llm.factory import create_chat_model, create_embedding_model
from core.rag.document_loader import FinanceDocumentLoader
from core.rag.retriever import RetrieverFactory
from core.rag.text_splitter import FinanceTextSplitter
from core.rag.vector_store import VectorStoreManager
from utils.file_utils import ensure_dir, read_text_file
from utils.logging_utils import get_logger
from utils.settings import AppSettings, get_settings

logger = get_logger(__name__)


class AppContainer:
    """Initialize and expose reusable app services."""

    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings
        self._project_root = Path(__file__).resolve().parents[1]

        upload_dir = self._resolve_path(settings.upload_dir)
        vector_db_dir = self._resolve_path(settings.vector_db_dir)
        memory_dir = self._resolve_path(settings.memory_dir)

        ensure_dir(upload_dir)
        ensure_dir(vector_db_dir)
        ensure_dir(memory_dir)

        embedding_api_key = settings.embedding_api_key or settings.llm_api_key
        embedding_base_url = settings.embedding_base_url or settings.llm_base_url

        self.embedding_model = create_embedding_model(
            provider=settings.llm_provider,
            model_name=settings.embedding_model,
            api_key=embedding_api_key,
            base_url=embedding_base_url,
        )

        self.chat_model = create_chat_model(
            provider=settings.llm_provider,
            model_name=settings.llm_model,
            api_key=settings.llm_api_key,
            base_url=settings.llm_base_url,
            temperature=settings.temperature,
        )

        self.document_loader = FinanceDocumentLoader()
        self.text_splitter = FinanceTextSplitter()
        self.vector_store = VectorStoreManager(
            persist_directory=str(vector_db_dir),
            embedding_function=self.embedding_model,
        )
        self.retriever_factory = RetrieverFactory(self.vector_store)

        self.memory_manager = MemoryManager(str(memory_dir))
        self.tool_caller = ToolCaller()
        self.planner = TaskPlanner()

        system_prompt_path = self._resolve_path(settings.system_prompt_file)
        system_prompt = read_text_file(system_prompt_path)
        self.agent_executor = AgentExecutor(
            planner=self.planner,
            tool_caller=self.tool_caller,
            memory_manager=self.memory_manager,
            llm=self.chat_model,
            system_prompt=system_prompt,
        )

    def ingest_documents(self, file_paths: list[str]) -> int:
        """Load, split, and index uploaded files."""

        docs = self.document_loader.load_files(file_paths)
        chunks = self.text_splitter.split_documents(docs)
        count = self.vector_store.add_documents(chunks)
        logger.info("Indexed %s chunks from %s files", count, len(file_paths))
        return count

    def ask(self, question: str, session_id: str) -> dict[str, object]:
        """Run agent with selected retriever strategy."""

        retriever = self.retriever_factory.build(
            strategy=self.settings.retrieval_strategy,
            top_k=self.settings.top_k,
        )
        return self.agent_executor.ask(
            question=question,
            session_id=session_id,
            retriever=retriever,
        )

    def save_upload(self, filename: str, content: bytes) -> str:
        """Save uploaded file and return local path."""

        target = self._resolve_path(self.settings.upload_dir) / filename
        target.write_bytes(content)
        return str(target)

    def _resolve_path(self, path_value: str) -> Path:
        """Resolve a project-relative path into an absolute path."""

        path = Path(path_value)
        if path.is_absolute():
            return path
        return self._project_root / path


@lru_cache(maxsize=1)
def get_container() -> AppContainer:
    """Get singleton app container for dependency injection."""

    return AppContainer(settings=get_settings())
