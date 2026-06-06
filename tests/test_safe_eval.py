import pytest

from ai_math_lab.safe_eval import SafeEvalError, evaluate


def test_safe_expression_evaluation() -> None:
    assert evaluate("(n*n + n) % 2 == 0", {"n": 7}) is True
    assert evaluate("n >= 0 and not (n == 3)", {"n": 4}) is True
    assert evaluate("(+n)**3 // 2", {"n": 4}) == 32
    assert evaluate("-n < 0 or n == 0", {"n": 2}) is True


@pytest.mark.parametrize(
    "expression",
    [
        "__import__('os')",
        "n.bit_length",
        "n[0]",
        "[x for x in (n,)]",
        "(lambda: n)()",
        "unknown == 1",
        "'text'",
        "[n]",
        "{'n': n}",
        "{n}",
        "(x := n) == 1",
        "True",
    ],
)
def test_rejects_unsafe_expressions(expression: str) -> None:
    with pytest.raises(SafeEvalError):
        evaluate(expression, {"n": 1})
