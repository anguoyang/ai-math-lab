# Problem schema

Problem files are YAML mappings.

## Required fields

- `id`: stable identifier used for generated filenames.
- `title`: human-readable title.
- `claim`: informal mathematical claim.
- `domain`: domain label such as `Nat`.
- `variables`: exactly one variable in the MVP, with `type: int` and inclusive `min` and `max` bounds.
- `counterexample_check.expression`: safe Boolean expression checked at every value.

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
```

## Optional Lean configuration

```yaml
lean:
  project_dir: "lean"
  theorem: "square_add_self_even"
```

If no counterexample is found, the CLI runs `lake build` and checks the theorem when `lake` is available.

## Optional embedded AI plan

```yaml
ai_plan:
  mode: embedded
  source: chatgpt
  status: candidate
  restated_claim: "For every n : Nat, n^2 + n is even."
  definitions:
    - "Even m means there exists k with m = k + k."
  edge_cases:
    - "n = 0"
  possible_counterexamples:
    - "Check small natural numbers."
  proof_strategy: "Factor n^2 + n as n(n+1)."
  auxiliary_lemmas:
    - "One of two consecutive natural numbers is even."
  suggested_lean_statement: |
    theorem square_add_self_even (n : Nat) : Even (n * n + n) := by
      omega
  suggested_lean_proof: |
    by
      omega
  confidence: "high"
  unverified_notes:
    - "The Lean proof must still be compiled."
```

`ai_plan` is optional. In the MVP, `mode` is `embedded` and `status` is `candidate`; other values are rejected. It never changes search or Lean status.

## Safe expression subset

Allowed: declared integer variables, integer constants, `+`, `-`, `*`, `//`, `%`, `**`, unary `+` and `-`, comparisons, `and`, `or`, `not`, and parentheses. Every other AST node is rejected.
