# Vision

AI Math Lab is not trying to replace mathematicians. It explores a workflow in which AI-generated mathematical reasoning is inspectable, testable, and verifiable.

Language models can suggest useful proof directions, but fluent text is not mathematical evidence. A useful discovery system preserves the distinction between a proposed argument, finite experimental evidence, and a theorem checked by a proof assistant.

The long-term loop combines:

1. human choice of problems, definitions, and promising ideas;
2. optional AI planning for proof strategies and auxiliary lemmas;
3. finite computation that can quickly disprove universal claims;
4. explicit translation of selected statements into Lean;
5. Lean and Mathlib as the authority on what has formally passed;
6. reports retaining failures, assumptions, and unresolved conjectures.

Every transition should remain visible: the claim, tested ranges, counterexamples, planner suggestions, Lean statements, compiler output, and final status.

The MVP is intentionally small and local. No API key is required, finite search is exhaustive only over configured bounded integer ranges, and Lean is optional at runtime.
