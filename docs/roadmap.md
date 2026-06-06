# Roadmap

## Phase 0: local verification loop

Load claims from YAML, run local checks, invoke Lean when available, and produce evidence-focused Markdown reports.

## Phase 1: counterexample search

Expand finite domains and search strategies while keeping bounds, completeness, and discovered assignments explicit.

## Phase 2: LLM proof planner

Add an opt-in planner proposing proof sketches and auxiliary lemmas. Planner output remains untrusted until translated and checked.

## Phase 3: Lean error repair

Use structured Lean diagnostics to suggest small proof repairs, preserving and rechecking every revision.

## Phase 4: Mathlib / LeanSearch integration

Retrieve relevant definitions and theorems to ground proof plans in available formal libraries.

## Phase 5: conjecture generation

Generate candidate conjectures from patterns and failed attempts, label them conjectural, and route them through counterexample and verification stages.

Every phase must distinguish computation, model suggestions, formal proof, failure, and unknown status. This roadmap is not a claim that the project can solve open problems.
