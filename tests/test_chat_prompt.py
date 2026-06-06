from pathlib import Path

from ai_math_lab.chat_prompt import render_chat_prompt, write_chat_prompt
from ai_math_lab.problem import load_problem


EXAMPLES = Path(__file__).parents[1] / "examples" / "number_theory"


def test_chat_prompt_has_required_structure() -> None:
    problem = load_problem(EXAMPLES / "square_add_self_even.yaml")
    prompt = render_chat_prompt(problem)

    for heading in (
        "Restated claim",
        "Definitions",
        "Edge cases",
        "Possible counterexamples",
        "Proof strategy",
        "Auxiliary lemmas",
        "Suggested Lean theorem statement",
        "Suggested Lean proof attempt",
        "Confidence level",
        "What remains unverified",
    ):
        assert heading in prompt
    assert "Do not claim the theorem is proven" in prompt
    assert "Natural-language reasoning is only a candidate" in prompt
    assert "Lean verification is required for formal proof status" in prompt


def test_write_chat_prompt(tmp_path: Path) -> None:
    problem = load_problem(EXAMPLES / "square_add_self_even.yaml")

    path = write_chat_prompt(problem, tmp_path)

    assert path == tmp_path / "square_add_self_even.md"
    assert problem.claim in path.read_text(encoding="utf-8")
