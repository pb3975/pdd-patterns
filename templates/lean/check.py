#!/usr/bin/env python3
import pathlib
import re
import shutil
import subprocess
import tempfile


def run(command, cwd, expected=0):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=90)
    output = result.stdout + result.stderr
    if result.returncode != expected:
        raise AssertionError(f"{command[0]} exited {result.returncode}, expected {expected}:\n{output}")
    return output

def axiom_reports(output):
    found = re.findall(r"'([^']+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)", output)
    return {name: set(re.split(r",\s*", axioms)) if axioms else set() for name, axioms in found}

def lean_check(directory, lean):
    source = (directory / "Patterns.lean").read_text()
    assert not re.search(r"\b(sorry|admit|axiom|unsafe)\b", source), "Unreviewed proof escape"
    output = run([lean, "Patterns.lean"], directory)
    assert "sorryAx" not in output, output
    allowed_axioms = {"propext", "Classical.choice", "Quot.sound"}
    reports = axiom_reports(output)
    assert set(reports) == {"allow_exactly", "clamp_bounded", "clamp_idempotent", "clamp_preserves", "clamp_caps"}, output
    for axioms in reports.values():
        assert axioms <= allowed_axioms, output
    print("PASS Lean definitions: exact acceptance, clamp bound/idempotence, preserve-inside and cap-outside")
    # Each mutation names the theorems that it makes false. Together they cover every theorem,
    # and both directions of allow_exactly, so a weakened theorem fails this check.
    mutations = [
        ("strict boundary", "decide (spent + amount ≤ limit)", "decide (spent + amount < limit)", {"allow_exactly"}),
        ("overspend-by-one boundary", "decide (spent + amount ≤ limit)", "decide (spent + amount ≤ limit + 1)", {"allow_exactly"}),
        ("return-input clamp", "min limit value", "value", {"clamp_bounded", "clamp_caps"}),
        ("constant-zero clamp", "min limit value", "0", {"clamp_preserves", "clamp_caps"}),
        ("add-one clamp", "min limit value", "min limit (value + 1)", {"clamp_idempotent", "clamp_preserves"}),
    ]
    assert set().union(*(broken for *_, broken in mutations)) == set(reports), "A theorem has no negative control"
    for name, old, new, broken in mutations:
        mutant = source.replace(old, new)
        assert mutant != source
        (directory / "Broken.lean").write_text(mutant)
        result = subprocess.run([lean, "Broken.lean"], cwd=directory, text=True, capture_output=True, timeout=90)
        output = result.stdout + result.stderr
        assert result.returncode != 0, f"Lean accepted {name} mutation"
        assert "unexpected token" not in output and "unknown module" not in output, output
        assert "error:" in output and any(text in output for text in ("omega could not prove", "Type mismatch", "type mismatch", "unsolved goals")), output
        # Lean records sorryAx for a theorem whose proof failed.
        rejected = {theorem for theorem, axioms in axiom_reports(output).items() if "sorryAx" in axioms}
        assert broken <= rejected, f"Lean accepted {name} mutation for {sorted(broken - rejected)}:\n{output}"
        print(f"PASS Lean semantic {name} mutation: rejected {', '.join(sorted(broken))}")


if __name__ == "__main__":
    binary = shutil.which("lean")
    if binary is None:
        raise SystemExit("Missing lean; follow README.md. This is not a successful proof check.")
    source = pathlib.Path(__file__).resolve().parent
    version = run([binary, "--version"], source)
    assert re.search(r"(?<![0-9.])4[.]34[.]0(?![0-9.])", version), version
    with tempfile.TemporaryDirectory(prefix="pdd-lean-check-") as temporary:
        directory = pathlib.Path(temporary)
        shutil.copyfile(source / "lean-toolchain", directory / "lean-toolchain")
        for artifact in source.glob("*.lean"):
            shutil.copyfile(artifact, directory / artifact.name)
        lean_check(directory, binary)
