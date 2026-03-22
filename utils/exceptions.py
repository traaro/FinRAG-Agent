"""Custom exception classes for the FinRAG-Agent project."""


class FinRAGException(Exception):
    """Base exception for project-specific errors."""


class UnsupportedFileTypeError(FinRAGException):
    """Raised when an unsupported document format is uploaded."""


class ToolExecutionError(FinRAGException):
    """Raised when agent tool execution fails."""


class LLMConfigurationError(FinRAGException):
    """Raised when model provider configuration is invalid."""
