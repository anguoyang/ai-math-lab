"""Command-line interface for AI Math Lab."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from .chat_prompt import write_chat_prompt
from .counterexample import search
from .lean_runner import not_configured, run, skipped
from .problem import Problem, ProblemError, load_problem
from .report import write_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-math-lab",
        description="Local counterexample search and optional Lean verification.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("check", help="check one YAML problem")
    check.add_argument("problem", type=Path)
    check.add_argument(
        "--plan", type=Path, help="external candidate proof plan in Markdown"
    )
    check.add_argument(
        "--reports-dir", type=Path, default=Path("reports"), help=argparse.SUPPRESS
    )

    prompt = commands.add_parser(
        "make-chat-prompt", help="generate a prompt for manual web chat use"
    )
    prompt.add_argument("problem", type=Path)
    prompt.add_argument(
        "--output-dir", type=Path, default=Path("chat_prompts"), help=argparse.SUPPRESS
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        problem = load_problem(args.problem)
        if args.command == "check":
            return _check(problem, args.plan, args.reports_dir)
        if args.command == "make-chat-prompt":
            path = write_chat_prompt(problem, args.output_dir)
            print(f"Chat prompt: {path.resolve()}")
            return 0
    except (ProblemError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return 2


def _check(problem: Problem, plan_path: Path | None, reports_dir: Path) -> int:
    external_plan = None
    if plan_path is not None:
        external_plan = plan_path.read_text(encoding="utf-8")

    counterexample = search(problem)
    theorem = problem.lean.theorem if problem.lean else None
    if counterexample.status == "COUNTEREXAMPLE_FOUND":
        lean = skipped(theorem, "A counterexample was found; Lean verification was skipped.")
    elif counterexample.status == "FAILED":
        lean = skipped(theorem, "Counterexample search failed; Lean verification was skipped.")
    elif problem.lean is None:
        lean = not_configured()
    else:
        lean = run(problem.lean)

    report_path = write_report(
        problem, counterexample, lean, external_plan, reports_dir
    )
    print(f"Problem: {problem.id}")
    if counterexample.counterexample:
        assignment = ", ".join(
            f"{name}={value}" for name, value in counterexample.counterexample.items()
        )
        print(
            f"Counterexample search: {counterexample.status} ({assignment}; "
            f"{counterexample.checked} assignments checked)"
        )
    else:
        print(
            f"Counterexample search: {counterexample.status} "
            f"({counterexample.checked} assignments checked)"
        )
    print(f"Lean verification: {lean.status} - {lean.detail}")
    print(f"Report: {report_path.resolve()}")
    return 2 if counterexample.status == "FAILED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
