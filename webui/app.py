"""Streamlit frontend for FinRAG-Agent."""

import streamlit as st

try:
    from webui.api_client import FinRAGApiClient
except ModuleNotFoundError:
    # Fallback for direct script execution: `streamlit run webui/app.py`
    from api_client import FinRAGApiClient

st.set_page_config(page_title="FinRAG-Agent", page_icon=":bar_chart:", layout="wide")

st.title("FinRAG-Agent")
st.caption("Lightweight RAG + AI Agent assistant for personal finance Q&A")

with st.sidebar:
    st.header("Backend Config")
    api_url = st.text_input("API Base URL", value="http://127.0.0.1:8000")
    session_id = st.text_input("Session ID", value="demo-session")

client = FinRAGApiClient(base_url=api_url)

st.subheader("1) Upload Documents")
uploaded_files = st.file_uploader(
    "Upload finance files (.pdf, .txt, .md, .docx)",
    type=["pdf", "txt", "md", "docx"],
    accept_multiple_files=True,
)

if st.button("Ingest Uploaded Files", use_container_width=True):
    if not uploaded_files:
        st.warning("Please upload at least one file.")
    else:
        with st.spinner("Uploading and indexing..."):
            try:
                result = client.upload_documents(uploaded_files)
                st.success(
                    f"Indexed {result['chunks_indexed']} chunks from {len(result['files'])} files."
                )
            except Exception as exc:  # noqa: BLE001
                st.error(f"Upload failed: {exc}")

st.subheader("2) Ask Questions")
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if question := st.chat_input("Ask a personal finance question grounded by your documents"):
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = client.ask(question=question, session_id=session_id)
                answer = response["answer"]
                st.markdown(answer)

                with st.expander("Agent Metadata"):
                    st.json(
                        {
                            "plan": response.get("plan", []),
                            "tool_outputs": response.get("tool_outputs", []),
                            "retrieved_docs": response.get("retrieved_docs", 0),
                        }
                    )

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )
            except Exception as exc:  # noqa: BLE001
                error_message = f"Request failed: {exc}"
                st.error(error_message)
                st.session_state.messages.append(
                    {"role": "assistant", "content": error_message}
                )
