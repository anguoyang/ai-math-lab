"""Lean subprocess integration."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import shutil
import subprocess

from .problem import LeanConfig


@dataclass(frozen=True)
class LeanResult:
    status: str
    theorem: str | None
    detail: str
    stdout: str = ""
    stderr: str = ""


_THEOREM_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_'.]*(?:\.[A-Za-z_][A-Za-z0-9_'.]*)*")


def not_configured() -> LeanResult:
    return LeanResult("NOT_CONFIGURED", None, "No Lean theorem is configured.")


def skipped(theorem: str | None, reason: str) -> LeanResult:
    return LeanResult("SKIPPED", theorem, reason)


def run(config: LeanConfig, base_dir: str | Path = ".") -> LeanResult:
    """Run Lake build, then check that the configured theorem resolves."""

    if _THEOREM_NAME.fullmatch(config.theorem) is None:
        return LeanResult("FAILED", config.theorem, "Invalid Lean theorem name.")

    base_path = Path(base_dir).resolve()
    project_dir = (base_path / config.project_dir).resolve()
    if not project_dir.is_relative_to(base_path):
        return LeanResult(
            "FAILED",
            config.theorem,
            "Lean project directory must remain inside the repository.",
        )
    if shutil.which("lake") is None:
        return LeanResult(
            "NOT_AVAILABLE",
            config.theorem,
            "Lean not available: the 'lake' executable was not found.",
        )
    if not project_dir.is_dir():
        return LeanResult(
            "FAILED",
            config.theorem,
            f"Lean project directory does not exist: {project_dir}",
        )

    build = _run(["lake", "build"], project_dir)
    if build.returncode != 0:
        return LeanResult(
            "FAILED",
            config.theorem,
            "The Lean project failed to build.",
            build.stdout,
            build.stderr,
        )

    theorem_check = _run(
        ["lake", "env", "lean", "--stdin"],
        project_dir,
        f"import AiMathLab\n#check {config.theorem}\n",
    )
    stdout = _join_output(build.stdout, theorem_check.stdout)
    stderr = _join_output(build.stderr, theorem_check.stderr)
    if theorem_check.returncode != 0:
        return LeanResult(
            "FAILED",
            config.theorem,
            f"The project built, but Lean did not resolve theorem '{config.theorem}'.",
            stdout,
            stderr,
        )
    return LeanResult(
        "PASSED",
        config.theorem,
        "The Lean project built successfully and the configured theorem resolved.",
        stdout,
        stderr,
    )


def _run(
    command: list[str], cwd: Path, input_text: str | None = None
) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            command,
            cwd=cwd,
            input=input_text,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        return subprocess.CompletedProcess(
            command,
            124,
            exc.stdout or "",
            f"Lean command timed out after 300 seconds. {exc.stderr or ''}".strip(),
        )
    except OSError as exc:
        return subprocess.CompletedProcess(command, 1, "", str(exc))


def _join_output(first: str, second: str) -> str:
    return "\n".join(value.strip() for value in (first, second) if value.strip())
