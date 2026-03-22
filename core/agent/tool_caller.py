"""Tool registration and invocation framework for agent actions."""

from __future__ import annotations

import ast
import operator
from collections.abc import Callable

from utils.exceptions import ToolExecutionError


class ToolCaller:
    """Registry-based tool caller with safe execution wrappers."""

    def __init__(self) -> None:
        self._tools: dict[str, Callable[[str], str]] = {}
        self._register_builtin_tools()

    def register_tool(self, name: str, handler: Callable[[str], str]) -> None:
        """Register a custom tool function by name."""

        self._tools[name] = handler

    def list_tools(self) -> list[str]:
        """Return all registered tool names."""

        return sorted(self._tools.keys())

    def call(self, name: str, tool_input: str) -> str:
        """Invoke a tool and normalize error surfaces."""

        handler = self._tools.get(name)
        if handler is None:
            raise ToolExecutionError(f"Tool not found: {name}")

        try:
            return handler(tool_input)
        except Exception as exc:  # noqa: BLE001
            raise ToolExecutionError(f"Tool execution failed for {name}: {exc}") from exc

    def _register_builtin_tools(self) -> None:
        self.register_tool("calculator", self._calculator)

    def _calculator(self, expression: str) -> str:
        """Safely evaluate basic arithmetic expressions via AST."""

        allowed_ops: dict[type[ast.operator], Callable[[float, float], float]] = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
        }

        def eval_node(node: ast.AST) -> float:
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return float(node.value)
            if isinstance(node, ast.BinOp) and type(node.op) in allowed_ops:
                left = eval_node(node.left)
                right = eval_node(node.right)
                return allowed_ops[type(node.op)](left, right)
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
                return -eval_node(node.operand)
            raise ValueError("Unsupported expression")

        parsed = ast.parse(expression, mode="eval")
        result = eval_node(parsed.body)
        return str(result)
