"""Finite counterexample search."""

from __future__ import annotations

from dataclasses import dataclass

from .problem import Problem
from .safe_eval import SafeEvalError, evaluate


@dataclass(frozen=True)
class CounterexampleResult:
    status: str
    checked: int
    counterexample: dict[str, int] | None = None
    error: str | None = None


def search(problem: Problem) -> CounterexampleResult:
    """Exhaustively check the configured inclusive integer range."""

    variable = problem.variable
    checked = 0
    for value in range(variable.minimum, variable.maximum + 1):
        assignment = {variable.name: value}
        try:
            outcome = evaluate(problem.expression, assignment)
        except SafeEvalError as exc:
            return CounterexampleResult("FAILED", checked, assignment, str(exc))
        if not isinstance(outcome, bool):
            return CounterexampleResult(
                "FAILED",
                checked,
                assignment,
                "counterexample expression must return a Boolean",
            )
        checked += 1
        if not outcome:
            return CounterexampleResult(
                "COUNTEREXAMPLE_FOUND", checked, assignment
            )
    return CounterexampleResult("PASSED", checked)
