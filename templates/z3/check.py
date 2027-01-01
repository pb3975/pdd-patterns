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

def z3_check(directory, z3):
    for name in ("boundary", "clamp"):
        output = run([z3, name + ".smt2"], directory)
        assert output.strip() == "unsat", (name, output)
        print(f"PASS Z3 {name}: unsat")
    boundary = (directory / "boundary.smt2").read_text()
    # Strict rejects a permitted amount. Overspend-by-one accepts a forbidden amount.
    for name, replacement, excess in [
        ("strict", "(< (+ spent amount) limit)", 0),
        ("overspend-by-one", "(<= (+ spent amount) (+ limit 1))", 1),
    ]:
        mutant = boundary.replace("(<= (+ spent amount) limit)", replacement)
        assert mutant != boundary
        mutant += "\n(get-value (spent amount limit))\n"
        (directory / "broken.smt2").write_text(mutant)
        # Z3 exits nonzero when get-value has no model, so read the verdict before the exit status.
        result = subprocess.run([z3, "broken.smt2"], cwd=directory, text=True, capture_output=True, timeout=90)
        output = result.stdout + result.stderr
        assert output.splitlines()[:1] == ["sat"], f"Z3 accepted {name} boundary mutation:\n{output}"
        assert result.returncode == 0, output
        values = dict((key, int(value)) for key, value in re.findall(r"\((spent|amount|limit)\s+([0-9]+)\)", output))
        assert set(values) == {"spent", "amount", "limit"}, output
        assert 0 <= values["spent"] <= values["limit"] and values["amount"] >= 0
        assert values["spent"] + values["amount"] == values["limit"] + excess
        print(f"PASS Z3 semantic {name} boundary mutation: sat, validated witness", values)
    clamp = (directory / "clamp.smt2").read_text()
    # Each mutation names the laws that it makes false. Together they cover every law.
    mutations = [
        ("unclamped", "n", ("bounded", "caps")),
        ("constant-zero", "0", ("preserves", "caps")),
        ("add-one", "(ite (<= (+ n 1) cap) (+ n 1) cap)", ("idempotent", "preserves")),
    ]
    laws = set(re.findall(r"\(define-fun (\w+) \(\) Bool", clamp))
    assert {law for *_, broken in mutations for law in broken} == laws, "A law has no negative control"
    for name, replacement, broken in mutations:
        mutant = clamp.replace("(ite (<= n cap) n cap)", replacement)
        assert mutant != clamp
        for law in broken:
            (directory / "broken-clamp.smt2").write_text(mutant + f"(assert (not {law}))\n(check-sat)\n")
            output = run([z3, "broken-clamp.smt2"], directory)
            assert output.split() == ["sat", "sat"], f"Z3 accepted {name} clamp mutation for {law}:\n{output}"
        print(f"PASS Z3 semantic {name} clamp mutation: sat against {', '.join(broken)}")


if __name__ == "__main__":
    binary = shutil.which("z3")
    if binary is None:
        raise SystemExit("Missing z3; follow README.md. This is not a successful proof check.")
    source = pathlib.Path(__file__).resolve().parent
    version = run([binary, "-version"], source)
    assert re.search(r"(?<![0-9.])4[.]15[.]4(?![0-9.])", version), version
    with tempfile.TemporaryDirectory(prefix="pdd-z3-check-") as temporary:
        directory = pathlib.Path(temporary)
        for artifact in source.glob("*.smt2"):
            shutil.copyfile(artifact, directory / artifact.name)
        z3_check(directory, binary)
