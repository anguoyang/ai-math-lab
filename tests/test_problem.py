from pathlib import Path

import pytest

from ai_math_lab.problem import ProblemError, load_problem


EXAMPLES = Path(__file__).parents[1] / "examples" / "number_theory"


def test_load_problem() -> None:
    problem = load_problem(EXAMPLES / "square_add_self_even.yaml")

    assert problem.id == "square_add_self_even"
    assert problem.variable.name == "n"
    assert problem.variable.minimum == 0
    assert problem.variable.maximum == 1000
    assert problem.lean is not None
    assert problem.lean.theorem == "square_add_self_even"
    assert problem.ai_plan is None


def test_load_embedded_ai_plan() -> None:
    problem = load_problem(EXAMPLES / "square_add_self_even_embedded_plan.yaml")

    assert problem.ai_plan is not None
    assert problem.ai_plan.mode == "embedded"
    assert problem.ai_plan.source == "chatgpt"
    assert problem.ai_plan.status == "candidate"
    assert "n(n+1)" in problem.ai_plan.proof_strategy
    assert "omega" in problem.ai_plan.suggested_lean_proof


def test_multiple_variables_are_rejected(tmp_path: Path) -> None:
    path = tmp_path / "invalid.yaml"
    path.write_text(
        """
id: invalid
title: Invalid
claim: Invalid
domain: Nat
variables:
  n: {type: int, min: 0, max: 1}
  m: {type: int, min: 0, max: 1}
counterexample_check:
  expression: "n == m"
""",
        encoding="utf-8",
    )

    with pytest.raises(ProblemError, match="exactly one variable"):
        load_problem(path)
