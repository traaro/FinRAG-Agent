"""Lightweight task planner for user requests."""

from dataclasses import dataclass


@dataclass(slots=True)
class PlanStep:
    """A single executable unit in an agent plan."""

    name: str
    description: str
    requires_tool: bool = False


class TaskPlanner:
    """Builds a simple execution plan from a natural-language query."""

    def build_plan(self, query: str) -> list[PlanStep]:
        """Return deterministic planning steps for transparent behavior."""

        lowered = query.lower()
        plan = [
            PlanStep(name="retrieve_context", description="Retrieve relevant KB chunks."),
            PlanStep(name="generate_answer", description="Synthesize grounded answer."),
        ]

        if any(token in lowered for token in ["calculate", "calc", "compute", "+", "-", "*", "/"]):
            plan.insert(
                0,
                PlanStep(
                    name="run_calculator",
                    description="Use calculator tool for arithmetic expressions.",
                    requires_tool=True,
                ),
            )

        return plan
