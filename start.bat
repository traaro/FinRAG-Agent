@echo off
setlocal

if not exist .venv (
  python -m venv .venv
)

call .venv\Scripts\activate.bat
pip install -r requirements.txt

start "FinRAG API" cmd /k uvicorn api.main:app --host 0.0.0.0 --port 8000
streamlit run webui/app.py --server.port 8501
