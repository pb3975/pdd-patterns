# Bound a value without changing it twice

Use this for an explicit upper-bound operation on nonnegative values. Define `clamp(cap, value) = min(cap, value)`.

Properties:

- The result is at most `cap`.
- Applying the same clamp twice gives the same result as applying it once.
- Values at or below the cap stay unchanged.
- Values above the cap return the cap.

Negative controls: change only the implementation and preserve the complete specification. Each property has at least one mutation that makes it false.

| Mutation | Properties it makes false |
| --- | --- |
| Return the input value | Bound, cap above |
| Return constant zero | Preserve within, cap above |
| Return `min(cap, value + 1)` | Idempotence, preserve within |

Constant zero satisfies both the bound and idempotence but violates the permitted result for positive values.

This is why bound and idempotence alone do not establish correct clamping. Useful permitted outcomes belong in the contract too.

- [Lean definition and theorems](../templates/lean/Patterns.lean).
- [Z3 model](../templates/z3/clamp.smt2).

Run each starter's `python3 check.py` after setup. These statements cover mathematical values. They do not establish that clamping money is the right business rule, nor do they model overflow, concurrent updates, or persistence.
