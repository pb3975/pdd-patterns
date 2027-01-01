# Z3 starter

Two separate mathematical models: inclusive boundary acceptance, and complete clamping. The clamp must stay bounded, be idempotent, preserve values within the cap, and return the cap above it. Variables are nonnegative, unbounded integers, including zero. The boundary model assumes `spent <= limit`.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python check.py
```

On Debian/Ubuntu, install your distribution's `python3-venv` package if the venv command reports that ensurepip is unavailable. Z3 must be exactly 4.15.4, supplied by `z3-solver==4.15.4.0`.

The correct models must return `unsat`: no violating input exists under the encoded assumptions. The temporary strict-boundary, overspend-by-one, unclamped, constant-zero, and add-one mutations must return `sat`. Each clamp mutation must return `sat` against every law that it names, and every law has at least one mutation. The boundary witnesses are read and checked: one is a permitted equality input, the other overspends by exactly one. `unknown`, a missing tool, or a parse error fails verification.

Copy this whole directory to start a project. Adapt the contract deliberately and preserve it when repairing the implementation. When you add a law to `clamp.smt2`, add it to the final assertion and add a mutation that makes it false to `check.py`. Add `python check.py` to your CI after installing requirements. No parent-repository files are required.

These results prove properties of the SMT-LIB models. They do not prove an application's source code, database state, concurrency behavior, machine overflow behavior, or user requirements. The encoding and solver are trusted.
