"""Copy-paste prompt generation for manual web chat workflows."""

from __future__ import annotations

from pathlib import Path

from .problem import Problem


_REQUIRED_SECTIONS = (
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
)


def render_chat_prompt(problem: Problem) -> str:
    variable = problem.variable
    lean_target = problem.lean.theorem if problem.lean else "not configured"
    sections = "\n".join(f"{index}. {name}" for index, name in enumerate(_REQUIRED_SECTIONS, 1))
    return f"""# AI Math Lab manual proof-planning prompt

You are helping prepare a candidate mathematical proof plan for later testing and Lean verification.

## Problem

- ID: `{problem.id}`
- Title: {problem.title}
- Claim: {problem.claim}
- Domain: `{problem.domain}`
- Finite search variable: `{variable.name}` from {variable.minimum} through {variable.maximum}, inclusive
- Counterexample expression: `{problem.expression}`
- Intended Lean theorem: `{lean_target}`

Analyze the claim and return a structured Markdown response with these sections:

{sections}

Be explicit about assumptions, uncertain steps, and any likely mismatch between the informal claim and the suggested Lean statement.

Do not claim the theorem is proven unless the Lean proof is actually verified.
Natural-language reasoning is only a candidate.
Lean verification is required for formal proof status.
"""


def write_chat_prompt(problem: Problem, output_dir: str | Path = "chat_prompts") -> Path:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{problem.id}.md"
    path.write_text(render_chat_prompt(problem), encoding="utf-8")
    return path
