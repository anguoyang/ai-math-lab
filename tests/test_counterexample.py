from pathlib import Path

from ai_math_lab.counterexample import search
from ai_math_lab.problem import load_problem


EXAMPLES = Path(__file__).parents[1] / "examples" / "number_theory"


def test_finds_false_even_square_counterexample() -> None:
    result = search(load_problem(EXAMPLES / "false_even_square.yaml"))

    assert result.status == "COUNTEREXAMPLE_FOUND"
    assert result.counterexample == {"n": 1}
    assert result.checked == 2


def test_no_counterexample_for_square_add_self_even() -> None:
    result = search(load_problem(EXAMPLES / "square_add_self_even.yaml"))

    assert result.status == "PASSED"
    assert result.counterexample is None
    assert result.checked == 1001
