# Accept exactly at the boundary

Use this when the requirement has both a safety condition and a useful permitted outcome. Rejecting every action can satisfy a one-way safety statement while breaking the product.

Contract: accept if and only if `amount <= limit - spent`, assuming nonnegative values and `spent <= limit`. Zero amount is allowed in these teaching examples. A real payment specification may exclude it.

Implementation: `spent + amount <= limit`.

The contract has two directions, so it needs two negative controls. Change only the implementation. Leave the contract and proof unchanged.

- Replace `<=` with `<`. The equality case becomes a counterexample: a permitted amount is rejected.
- Replace `limit` with `limit + 1`. Overspending by one becomes a counterexample: a forbidden amount is accepted.

With only the first control, a contract weakened to "permitted amounts are accepted" still passes every check, although it no longer forbids overspending.

- [Lean definition and theorem](../templates/lean/Patterns.lean): proves the relation for the actual Lean definition.
- [Z3 model](../templates/z3/boundary.smt2): proves the relation for a separate integer model.

Run each starter's `python3 check.py` after its setup. They verify the correct artifact and reject both semantic mutations. Neither proves an account database or concurrent payment service.
