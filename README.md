# AI Math Lab

**AI-assisted mathematical discovery with counterexample search, proof planning, and Lean-based formal verification.**

The goal is not to build a chatbot that gives plausible math answers.

AI Math Lab is an experimental local workflow connecting human mathematical intuition, finite counterexample search, optional AI proof planning, Lean-based formal verification, and honest Markdown reporting. AI-generated reasoning is only a candidate. Counterexample search and Lean verification are the source of truth.

## Core workflow

1. Start from an informal mathematical claim.
2. Search for finite counterexamples.
3. Optionally use AI to propose proof strategies and auxiliary lemmas.
4. Translate selected claims into Lean.
5. Let Lean verify what has actually been proven.
6. Report what passed, what failed, and what remains conjectural.

## No API key required

The verification loop works without an LLM, account, or API key. The MVP supports three modes:

- **No-AI mode:** load YAML, search for counterexamples, optionally run Lean, and write a report.
- **Chat-assisted mode:** generate a prompt for a web chat tool, save its answer manually as Markdown, and pass that candidate plan to `check --plan`.
- **Embedded plan mode:** keep a previously prepared candidate proof plan in problem YAML under `ai_plan`.

API-based planning may be added later, but it is not required for the core workflow. The project does not automate or scrape web chat tools and does not store credentials.

## Quickstart

Python 3.10 or newer is required.

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ai_math_lab.cli check examples/number_theory/false_even_square.yaml
python -m ai_math_lab.cli make-chat-prompt examples/number_theory/square_add_self_even.yaml
```

On systems where Python 3 is exposed only as `python3`, substitute `python3` in these commands.

To include a plan copied from ChatGPT, Claude, or Gemini:

```bash
python -m ai_math_lab.cli check examples/number_theory/square_add_self_even.yaml \
  --plan plans/square_add_self_even.md
```

Reports are written to `reports/<problem_id>.md`. Prompts are written to `chat_prompts/<problem_id>.md`.

## Problem format

```yaml
id: square_add_self_even
title: "n^2 + n is even"
claim: "For every natural number n, n^2 + n is even."
domain: "Nat"
variables:
  n:
    type: int
    min: 0
    max: 1000
counterexample_check:
  expression: "(n*n + n) % 2 == 0"
lean:
  project_dir: "lean"
  theorem: "square_add_self_even"
```

Expressions use a restricted AST interpreter. Imports, calls, attributes, subscripts, comprehensions, lambdas, containers, strings, assignment expressions, and undeclared names are rejected.

## Example report snippets

A false claim:

```text
Status: COUNTEREXAMPLE_FOUND
Counterexample: n = 1
Diagnosis: The claim is false under the tested domain.
Lean Verification: SKIPPED
```

Finite evidence without Lean:

```text
Status: PASSED
Checked range: n = 0..1000
Lean Verification: NOT_AVAILABLE
Diagnosis: No counterexample was found in the configured range, but this is not a proof.
The claim remains conjectural in this workflow.
```

## Lean

The `lean/` directory is a minimal Lake project using Mathlib. When `lake` is available, the CLI runs `lake build`, then checks that the configured theorem resolves. If Lean is absent or fails, the report says so without upgrading finite evidence into proof.

## Roadmap

The current milestone is a local verification loop. Later phases cover richer counterexample search, an opt-in LLM planner, Lean error repair, Mathlib/LeanSearch integration, and carefully labeled conjecture generation. See [docs/roadmap.md](docs/roadmap.md).

AI Math Lab is experimental infrastructure. It does not claim to solve open mathematical problems or replace mathematicians.
