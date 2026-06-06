# Design

The MVP is a local Python CLI with an optional Lean subprocess boundary.

## Components

- **Problem loader:** `problem.py` validates YAML and creates typed problem, variable, Lean, and embedded-plan records.
- **Safe evaluator:** `safe_eval.py` interprets a small AST whitelist without Python `eval`.
- **Counterexample search:** `counterexample.py` exhaustively checks the configured single integer range.
- **Planner abstraction:** `planner.py` provides an offline mock, manual chat prompt planner, and unimplemented future API planner.
- **Chat prompt generator:** `chat_prompt.py` creates copy-paste prompts without network access.
- **Lean runner:** `lean_runner.py` detects `lake`, runs `lake build`, checks the configured theorem, and captures output.
- **Report generator:** `report.py` renders evidence, candidate plans, verification status, and diagnosis.

## Status and trust

Finite search reports `PASSED`, `COUNTEREXAMPLE_FOUND`, or `FAILED`. A finite pass is not proof. Lean separately reports `PASSED`, `FAILED`, `SKIPPED`, `NOT_AVAILABLE`, or `NOT_CONFIGURED`.

Problem expressions are data and are never passed to Python `eval`. Embedded and external chat plans are untrusted text artifacts; they are not executed and never change verification status. Lean is invoked with fixed subprocess commands in the configured project directory.

## MVP limits

Exactly one bounded integer variable is supported. Search is exhaustive and single-process. No online planner or API-key handling exists. Reports and prompts are local Markdown files.
