"""Problem definition loading and validation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Any

import yaml


class ProblemError(ValueError):
    """Raised when a problem file does not match the supported schema."""


@dataclass(frozen=True)
class Variable:
    name: str
    type: str
    minimum: int
    maximum: int


@dataclass(frozen=True)
class LeanConfig:
    project_dir: str
    theorem: str


@dataclass(frozen=True)
class AIPlan:
    mode: str
    source: str
    status: str
    restated_claim: str = ""
    definitions: tuple[str, ...] = ()
    edge_cases: tuple[str, ...] = ()
    possible_counterexamples: tuple[str, ...] = ()
    proof_strategy: str = ""
    auxiliary_lemmas: tuple[str, ...] = ()
    suggested_lean_statement: str = ""
    suggested_lean_proof: str = ""
    confidence: str = ""
    unverified_notes: tuple[str, ...] = ()


@dataclass(frozen=True)
class Problem:
    id: str
    title: str
    claim: str
    domain: str
    variable: Variable
    expression: str
    lean: LeanConfig | None = None
    ai_plan: AIPlan | None = None


_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


def load_problem(path: str | Path) -> Problem:
    """Load and validate one YAML problem."""

    problem_path = Path(path)
    try:
        raw = yaml.safe_load(problem_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ProblemError(f"could not read {problem_path}: {exc}") from exc
    except yaml.YAMLError as exc:
        raise ProblemError(f"invalid YAML in {problem_path}: {exc}") from exc

    if not isinstance(raw, dict):
        raise ProblemError("problem document must be a mapping")

    problem_id = _required_string(raw, "id")
    if _ID_PATTERN.fullmatch(problem_id) is None:
        raise ProblemError("'id' may contain only letters, digits, '-' and '_'")

    variables = _required_mapping(raw, "variables")
    if len(variables) != 1:
        raise ProblemError("the MVP requires exactly one variable")
    name, variable_raw = next(iter(variables.items()))
    if not isinstance(name, str) or not name.isidentifier():
        raise ProblemError(f"invalid variable name: {name!r}")
    if not isinstance(variable_raw, dict):
        raise ProblemError(f"variable {name!r} must be a mapping")
    if variable_raw.get("type") != "int":
        raise ProblemError(f"variable {name!r} must have type 'int'")
    minimum = _integer(variable_raw, "min", f"variable {name!r}")
    maximum = _integer(variable_raw, "max", f"variable {name!r}")
    if minimum > maximum:
        raise ProblemError(f"variable {name!r} has min greater than max")

    check = _required_mapping(raw, "counterexample_check")
    lean = _load_lean(raw.get("lean"))
    ai_plan = _load_ai_plan(raw.get("ai_plan"))

    return Problem(
        id=problem_id,
        title=_required_string(raw, "title"),
        claim=_required_string(raw, "claim"),
        domain=_required_string(raw, "domain"),
        variable=Variable(name, "int", minimum, maximum),
        expression=_required_string(check, "expression"),
        lean=lean,
        ai_plan=ai_plan,
    )


def _load_lean(value: Any) -> LeanConfig | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ProblemError("'lean' must be a mapping")
    return LeanConfig(
        project_dir=_required_string(value, "project_dir"),
        theorem=_required_string(value, "theorem"),
    )


def _load_ai_plan(value: Any) -> AIPlan | None:
    if value is None:
        return None
    if not isinstance(value, dict):
        raise ProblemError("'ai_plan' must be a mapping")
    mode = _required_string(value, "mode")
    status = _required_string(value, "status")
    if mode != "embedded":
        raise ProblemError("'ai_plan.mode' must be 'embedded'")
    if status != "candidate":
        raise ProblemError("'ai_plan.status' must be 'candidate'")
    return AIPlan(
        mode=mode,
        source=_required_string(value, "source"),
        status=status,
        restated_claim=_optional_string(value, "restated_claim"),
        definitions=_string_list(value, "definitions"),
        edge_cases=_string_list(value, "edge_cases"),
        possible_counterexamples=_string_list(value, "possible_counterexamples"),
        proof_strategy=_optional_string(value, "proof_strategy"),
        auxiliary_lemmas=_string_list(value, "auxiliary_lemmas"),
        suggested_lean_statement=_optional_string(value, "suggested_lean_statement"),
        suggested_lean_proof=_optional_string(value, "suggested_lean_proof"),
        confidence=_optional_string(value, "confidence"),
        unverified_notes=_string_list(value, "unverified_notes"),
    )


def _required_mapping(data: dict[str, Any], key: str) -> dict[str, Any]:
    value = data.get(key)
    if not isinstance(value, dict):
        raise ProblemError(f"{key!r} must be a mapping")
    return value


def _required_string(data: dict[str, Any], key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ProblemError(f"{key!r} must be a non-empty string")
    return value.strip()


def _optional_string(data: dict[str, Any], key: str) -> str:
    value = data.get(key, "")
    if not isinstance(value, str):
        raise ProblemError(f"{key!r} must be a string")
    return value.strip()


def _string_list(data: dict[str, Any], key: str) -> tuple[str, ...]:
    value = data.get(key, [])
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item.strip() for item in value
    ):
        raise ProblemError(f"{key!r} must be a list of non-empty strings")
    return tuple(item.strip() for item in value)


def _integer(data: dict[str, Any], key: str, context: str) -> int:
    value = data.get(key)
    if not isinstance(value, int) or isinstance(value, bool):
        raise ProblemError(f"{context} {key!r} must be an integer")
    return value
