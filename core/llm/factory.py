"""Provider-agnostic chat model and embedding builders."""

from langchain_community.embeddings import DashScopeEmbeddings
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from utils.exceptions import LLMConfigurationError


def create_chat_model(
    provider: str,
    model_name: str,
    api_key: str,
    base_url: str,
    temperature: float = 0.2,
):
    """Create a chat model using OpenAI-compatible APIs."""

    normalized = provider.lower()

    if normalized == "local":
        raise NotImplementedError(
            "Local model support is reserved as an extension point. "
            "Implement local adapters in core/llm/factory.py."
        )

    if not api_key:
        raise LLMConfigurationError("Missing LLM_API_KEY in environment configuration")

    if normalized not in {"openai", "qwen", "zhipu"}:
        raise LLMConfigurationError(f"Unsupported provider: {provider}")

    return ChatOpenAI(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
        temperature=temperature,
    )


def create_embedding_model(
    provider: str,
    model_name: str,
    api_key: str,
    base_url: str,
):
    """Create embedding model with provider override support."""

    normalized = provider.lower()

    if normalized == "local":
        raise NotImplementedError(
            "Local embedding support is reserved as an extension point."
        )

    if not api_key:
        raise LLMConfigurationError(
            "Missing EMBEDDING_API_KEY or LLM_API_KEY configuration"
        )

    if normalized == "qwen":
        return DashScopeEmbeddings(
            model=model_name,
            dashscope_api_key=api_key,
        )

    return OpenAIEmbeddings(
        model=model_name,
        api_key=api_key,
        base_url=base_url,
    )
