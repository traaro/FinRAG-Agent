"""End-to-end agent executor combining planning, tools, retrieval, and LLM generation."""

from dataclasses import asdict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.retrievers import BaseRetriever

from core.agent.memory_manager import MemoryManager
from core.agent.planner import TaskPlanner
from core.agent.tool_caller import ToolCaller
from core.rag.retriever import format_retrieved_docs


class AgentExecutor:
    """Coordinate all core modules into a single ask() interface."""

    def __init__(
        self,
        planner: TaskPlanner,
        tool_caller: ToolCaller,
        memory_manager: MemoryManager,
        llm,
        system_prompt: str,
    ) -> None:
        self._planner = planner
        self._tool_caller = tool_caller
        self._memory = memory_manager
        self._llm = llm
        self._system_prompt = system_prompt

    def ask(
        self,
        question: str,
        session_id: str,
        retriever: BaseRetriever,
    ) -> dict[str, object]:
        """Run the agent flow and return answer, plan, and metadata."""

        self._memory.append(session_id=session_id, role="user", content=question)
        plan = self._planner.build_plan(question)

        tool_outputs: list[dict[str, str]] = []
        if any(step.name == "run_calculator" for step in plan):
            expression = self._extract_expression(question)
            if expression:
                result = self._tool_caller.call("calculator", expression)
                tool_outputs.append(
                    {
                        "tool": "calculator",
                        "input": expression,
                        "output": result,
                    }
                )

        docs = retriever.invoke(question)
        context_block = format_retrieved_docs(docs)

        history = self._memory.get_recent(session_id=session_id, limit=6)
        history_text = "\n".join(
            f"{message['role']}: {message['content']}" for message in history
        )

        tool_block = (
            "\n".join(
                f"{item['tool']}({item['input']}) => {item['output']}"
                for item in tool_outputs
            )
            if tool_outputs
            else "No tool output"
        )

        user_prompt = (
            f"Question:\n{question}\n\n"
            f"Recent chat history:\n{history_text or 'No history'}\n\n"
            f"Tool outputs:\n{tool_block}\n\n"
            f"Retrieved context:\n{context_block or 'No retrieval result'}"
        )

        response = self._llm.invoke(
            [
                SystemMessage(content=self._system_prompt),
                HumanMessage(content=user_prompt),
            ]
        )
        answer = str(response.content)

        self._memory.append(session_id=session_id, role="assistant", content=answer)
        self._memory.persist(session_id=session_id)

        return {
            "answer": answer,
            "plan": [asdict(step) for step in plan],
            "tool_outputs": tool_outputs,
            "retrieved_docs": len(docs),
        }

    @staticmethod
    def _extract_expression(question: str) -> str:
        """Extract a compact arithmetic expression from user query."""

        allowed = set("0123456789.+-*/() ")
        candidate = "".join(ch for ch in question if ch in allowed).strip()
        return candidate
