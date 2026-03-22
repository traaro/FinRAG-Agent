# FinRAG-Agent

FinRAG-Agent is a lightweight open-source RAG + AI Agent assistant for personal finance Q&A.
It supports document ingestion, knowledge retrieval, multi-provider LLM access, and a web UI.

## Project Architecture

```
FinRAG-Agent/
|- README.md
|- requirements.txt
|- start.sh
|- start.bat
|- .gitignore
|- config/
|  |- .env.example
|  |- model_config.yaml
|  |- system_prompt.txt
|- core/
|  |- rag/
|  |  |- document_loader.py
|  |  |- text_splitter.py
|  |  |- vector_store.py
|  |  |- retriever.py
|  |- agent/
|  |  |- planner.py
|  |  |- tool_caller.py
|  |  |- memory_manager.py
|  |  |- agent_executor.py
|  |- llm/
|     |- factory.py
|- api/
|  |- main.py
|  |- dependencies.py
|  |- schemas.py
|- webui/
|  |- app.py
|  |- api_client.py
|- utils/
|  |- settings.py
|  |- logging_utils.py
|  |- exceptions.py
|  |- file_utils.py
|- examples/
|  |- README.md
|- data/
   |- uploads/
   |- chroma/
   |- memory/
```

### Module Responsibilities

- `core/rag`: Handles document parsing, chunking, vector indexing, and retrieval.
- `core/agent`: Handles planning, tool dispatching, memory lifecycle, and orchestration.
- `core/llm`: Exposes a unified LLM and embedding factory for OpenAI-compatible providers.
- `api`: FastAPI service layer exposing ingestion and Q&A endpoints.
- `webui`: Streamlit frontend for upload, chat, and quick testing.
- `config`: Environment and prompt templates.
- `utils`: Settings, logging, exceptions, and generic file helpers.

## Features

- Multi-format finance document ingestion (`.pdf`, `.txt`, `.md`, `.docx`)
- Chroma local vector store for low-cost deployment
- RAG-based Q&A with configurable retrieval strategy
- Basic AI Agent pipeline:
  - Planning
  - Tool calling
  - Conversation memory (short-term + long-term)
- Multi-LLM compatibility:
  - OpenAI API
  - Qwen (OpenAI-compatible endpoint)
  - Zhipu AI (OpenAI-compatible endpoint)
  - Placeholder interface for local open-source models
- FastAPI backend + Streamlit web interface

## Quick Start

### 1) Create environment

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Configure keys

```bash
cp config/.env.example config/.env
```

Update `config/.env` with your provider and API key.

### 4) Start services

Linux/Mac:

```bash
bash start.sh
```

Windows:

```bat
start.bat
```

Default URLs:

- API docs: `http://127.0.0.1:8000/docs`
- Web UI: `http://127.0.0.1:8501`

## API Overview

- `GET /health` health check
- `POST /v1/documents/upload` upload and ingest files
- `POST /v1/qa/ask` ask questions with RAG + Agent

## Local Development

Run backend only:

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Run frontend only:

```bash
streamlit run webui/app.py --server.port 8501
```

## Extensibility

- Add new retrieval strategies in `core/rag/retriever.py`
- Register custom tools in `core/agent/tool_caller.py`
- Add local model adapters in `core/llm/factory.py`
- Add API routers or auth middleware in `api/main.py`

## Open Source License

This project is released under the MIT License. See `LICENSE` if added.

## Disclaimer

FinRAG-Agent is for educational and productivity use. It does not provide financial advice.
