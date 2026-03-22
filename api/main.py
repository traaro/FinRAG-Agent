"""FastAPI entrypoint for FinRAG-Agent backend services."""

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile

from api.dependencies import AppContainer, get_container
from api.schemas import AskRequest, AskResponse, UploadResponse
from utils.exceptions import FinRAGException
from utils.logging_utils import setup_logging
from utils.settings import get_settings

setup_logging()
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Lightweight RAG + Agent backend for personal finance Q&A",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    """Simple health check endpoint."""

    return {"status": "ok"}


@app.post("/v1/documents/upload", response_model=UploadResponse)
async def upload_documents(
    files: list[UploadFile] = File(...),
    container: AppContainer = Depends(get_container),
) -> UploadResponse:
    """Upload documents, then parse and index into vector store."""

    if not files:
        raise HTTPException(status_code=400, detail="No files provided")

    saved_paths: list[str] = []
    file_names: list[str] = []

    try:
        for file in files:
            content = await file.read()
            path = container.save_upload(file.filename, content)
            saved_paths.append(path)
            file_names.append(file.filename)

        chunk_count = container.ingest_documents(saved_paths)
        return UploadResponse(files=file_names, chunks_indexed=chunk_count)
    except FinRAGException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Upload failed: {exc}") from exc


@app.post("/v1/qa/ask", response_model=AskResponse)
def ask_question(
    request: AskRequest,
    container: AppContainer = Depends(get_container),
) -> AskResponse:
    """Answer question with retrieval, planning, tools, and memory."""

    try:
        result = container.ask(question=request.question, session_id=request.session_id)
        return AskResponse(**result)
    except FinRAGException as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Q&A failed: {exc}") from exc
