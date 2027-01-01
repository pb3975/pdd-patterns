#!/usr/bin/env python3
"""Run each starter outside the repository, then confirm it rejects weakened contracts."""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
# The correct implementation still satisfies each weakened contract, so the proof alone
# cannot notice the change. A negative control must: (file, contract, weakened, expected failure).
WEAKENED = {
    "lean": [
        ("Patterns.lean", "allow spent amount limit = true ↔ amount ≤ limit - spent",
         "amount ≤ limit - spent → allow spent amount limit = true",
         "Lean accepted overspend-by-one boundary mutation"),
        ("Patterns.lean", "clamp limit (clamp limit value) = clamp limit value",
         "clamp limit (clamp limit value) = clamp limit (clamp limit value)",
         "Lean accepted add-one clamp mutation for ['clamp_idempotent']"),
    ],
    "z3": [
        ("boundary.smt2", "(not (= implementation contract))", "(and contract (not implementation))",
         "Z3 accepted overspend-by-one boundary mutation"),
        ("clamp.smt2", "(= (clamp (clamp value)) (clamp value))", "true",
         "Z3 accepted add-one clamp mutation for idempotent"),
    ],
    "bend": [
        ("LAWS.bend", "{App.allowed(True{}, authorized) == authorized : Bool}",
         "{authorized == authorized : Bool}",
         "Bend accepted enabled-allows-everyone mutation"),
    ],
}

for tool, weakened in WEAKENED.items():
    with tempfile.TemporaryDirectory(prefix=f"pdd-{tool}-standalone-") as temporary:
        target = pathlib.Path(temporary) / "starter"
        shutil.copytree(ROOT / "templates" / tool, target)
        subprocess.run([sys.executable, "check.py"], cwd=target, check=True, timeout=120)
        print(f"PASS {tool} standalone starter copied outside repository", flush=True)
        for name, contract, replacement, expected in weakened:
            artifact = target / name
            original = artifact.read_text()
            assert original.count(contract) == 1, (name, contract)
            artifact.write_text(original.replace(contract, replacement))
            result = subprocess.run([sys.executable, "check.py"], cwd=target, text=True, capture_output=True, timeout=120)
            artifact.write_text(original)
            assert result.returncode != 0 and expected in result.stderr, (name, replacement, result.stdout + result.stderr)
            print(f"PASS {tool} weakened contract rejected: {expected}", flush=True)
