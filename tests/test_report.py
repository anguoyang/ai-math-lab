from pathlib import Path

from ai_math_lab.counterexample import search
from ai_math_lab.lean_runner import skipped
from ai_math_lab.problem import load_problem
from ai_math_lab.report import write_report


EXAMPLES = Path(__file__).parents[1] / "examples" / "number_theory"


def test_report_generation_with_counterexample(tmp_path: Path) -> None:
    problem = load_problem(EXAMPLES / "false_even_square.yaml")
    result = search(problem)
    path = write_report(
        problem,
        result,
        skipped(None, "Counterexample found."),
        output_dir=tmp_path,
    )

    content = path.read_text(encoding="utf-8")
    assert path == tmp_path / "false_even_square.md"
    assert "# AI Math Lab Report: Every square is even" in content
    assert "**Counterexample:** `n = 1`" in content
    assert "The claim is false under the tested domain" in content


def test_embedded_and_external_plans_are_candidate_artifacts(tmp_path: Path) -> None:
    problem = load_problem(EXAMPLES / "square_add_self_even_embedded_plan.yaml")
    result = search(problem)
    path = write_report(
        problem,
        result,
        skipped("square_add_self_even", "Test does not run Lean."),
        external_plan="# Candidate chat response\n\nTry factoring.",
        output_dir=tmp_path,
    )

    content = path.read_text(encoding="utf-8")
    assert "## Embedded AI Plan" in content
    assert "This embedded plan is a candidate reasoning artifact" in content
    assert "n(n+1)" in content
    assert "## Chat-assisted Proof Plan" in content
    assert "This external chat plan is a candidate reasoning artifact" in content
    assert "# Candidate chat response" in content
