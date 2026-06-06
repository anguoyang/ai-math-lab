"""Honest Markdown report generation."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from .counterexample import CounterexampleResult
from .lean_runner import LeanResult
from .problem import AIPlan, Problem


_EMBEDDED_WARNING = (
    "This embedded plan is a candidate reasoning artifact and is not considered "
    "verified unless Lean accepts the corresponding proof."
)
_EXTERNAL_WARNING = (
    "This external chat plan is a candidate reasoning artifact and is not considered "
    "verified unless Lean accepts the corresponding proof."
)


def write_report(
    problem: Problem,
    counterexample: CounterexampleResult,
    lean: LeanResult,
    external_plan: str | None = None,
    output_dir: str | Path = "reports",
) -> Path:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{problem.id}.md"
    path.write_text(
        render_report(problem, counterexample, lean, external_plan),
        encoding="utf-8",
    )
    return path


def render_report(
    problem: Problem,
    counterexample: CounterexampleResult,
    lean: LeanResult,
    external_plan: str | None = None,
) -> str:
    variable = problem.variable
    lines = [
        f"# AI Math Lab Report: {problem.title}",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        "",
        "## Claim",
        "",
        problem.claim,
        "",
        "## Problem Metadata",
        "",
        f"- **ID:** `{problem.id}`",
        f"- **Domain:** `{problem.domain}`",
        f"- **Variables:** `{variable.name}: {variable.type}`",
        f"- **Search range:** `{variable.name} = {variable.minimum}..{variable.maximum}` (inclusive)",
        "",
        "## Counterexample Search",
        "",
        f"- **Expression:** `{problem.expression}`",
        f"- **Checked range:** `{variable.name} = {variable.minimum}..{variable.maximum}`",
        f"- **Assignments checked:** {counterexample.checked}",
        f"- **Status:** `{counterexample.status}`",
    ]
    if counterexample.counterexample:
        assignment = ", ".join(
            f"{name} = {value}" for name, value in counterexample.counterexample.items()
        )
        lines.append(f"- **Counterexample:** `{assignment}`")
    if counterexample.error:
        lines.append(f"- **Error:** {counterexample.error}")

    if problem.ai_plan is not None:
        lines.extend(["", "## Embedded AI Plan", "", f"> {_EMBEDDED_WARNING}", ""])
        lines.extend(_render_embedded_plan(problem.ai_plan))

    if external_plan is not None:
        lines.extend(
            [
                "",
                "## Chat-assisted Proof Plan",
                "",
                f"> {_EXTERNAL_WARNING}",
                "",
                external_plan.strip(),
            ]
        )

    lines.extend(
        [
            "",
            "## Lean Verification",
            "",
            f"- **Theorem name:** `{lean.theorem or 'not configured'}`",
            f"- **Status:** `{lean.status}`",
            f"- **Detail:** {lean.detail}",
        ]
    )
    if lean.stdout:
        lines.extend(["", "### stdout", "", "```text", lean.stdout, "```"])
    if lean.stderr:
        lines.extend(["", "### stderr", "", "```text", lean.stderr, "```"])

    lines.extend(["", "## Diagnosis", "", _diagnosis(counterexample, lean), ""])
    return "\n".join(lines)


def _render_embedded_plan(plan: AIPlan) -> list[str]:
    lines = [
        f"- **Mode:** `{plan.mode}`",
        f"- **Source:** `{plan.source}`",
        f"- **Status:** `{plan.status}`",
    ]
    _append_text(lines, "Restated claim", plan.restated_claim)
    _append_list(lines, "Definitions", plan.definitions)
    _append_list(lines, "Edge cases", plan.edge_cases)
    _append_list(lines, "Possible counterexamples", plan.possible_counterexamples)
    _append_text(lines, "Proof strategy", plan.proof_strategy)
    _append_list(lines, "Auxiliary lemmas", plan.auxiliary_lemmas)
    _append_code(lines, "Suggested Lean statement", plan.suggested_lean_statement)
    _append_code(lines, "Suggested Lean proof", plan.suggested_lean_proof)
    _append_text(lines, "Confidence", plan.confidence)
    _append_list(lines, "Unverified notes", plan.unverified_notes)
    return lines


def _append_text(lines: list[str], heading: str, value: str) -> None:
    if value:
        lines.extend(["", f"### {heading}", "", value])


def _append_list(lines: list[str], heading: str, values: tuple[str, ...]) -> None:
    if values:
        lines.extend(["", f"### {heading}", ""])
        lines.extend(f"- {value}" for value in values)


def _append_code(lines: list[str], heading: str, value: str) -> None:
    if value:
        lines.extend(["", f"### {heading}", "", "```lean", value, "```"])


def _diagnosis(counterexample: CounterexampleResult, lean: LeanResult) -> str:
    if counterexample.status == "COUNTEREXAMPLE_FOUND":
        return "The claim is false under the tested domain."
    if counterexample.status == "FAILED":
        return "Counterexample search failed, so this workflow reached no conclusion."
    if lean.status == "PASSED":
        return (
            "The claim has no finite counterexample in the configured range and "
            "the Lean project built successfully with the configured theorem resolved."
        )
    if lean.status in {"FAILED", "NOT_AVAILABLE"}:
        return (
            "No counterexample was found in the configured range, but this is not a proof. "
            "The claim remains conjectural in this workflow."
        )
    return (
        "No counterexample was found in the configured range, but this is not a proof. "
        "Formal verification was skipped or not configured, so the claim remains "
        "conjectural in this workflow."
    )
