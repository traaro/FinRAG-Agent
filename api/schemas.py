"""Pydantic schemas for API requests and responses."""

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """Request payload for question answering."""

    question: str = Field(..., description="User question")
    session_id: str = Field(default="default", description="Conversation session id")


class AskResponse(BaseModel):
    """Response payload for question answering."""

    answer: str
    plan: list[dict[str, object]]
    tool_outputs: list[dict[str, str]]
    retrieved_docs: int


class UploadResponse(BaseModel):
    """Response payload after document ingestion."""

    files: list[str]
    chunks_indexed: int
