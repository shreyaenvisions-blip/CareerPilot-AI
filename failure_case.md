# Failure-to-fix post-mortem

## Observed failure
A first-pass keyword matcher can produce false positives when a short skill token is found inside a longer word. For example, naive substring matching for `R` or `Go` could incorrectly label unrelated text as a skill.

## Root cause
Unbounded substring matching does not distinguish a complete skill term from a character sequence inside another word.

## Fix implemented
`src/agent/tools.py` uses regular-expression word boundaries around aliases, while allowing technical characters such as `+` and `#` where relevant. The canonical skill vocabulary and aliases are explicit and inspectable.

## Regression verification
Run `python -m eval.run_eval`. The 12 deterministic cases validate exact match scores, missing-skill labels, and question generation. Record the actual terminal output in the demo. This is a documented engineering failure mode and regression test; it is not a claim that an external Langfuse trace has been captured.
