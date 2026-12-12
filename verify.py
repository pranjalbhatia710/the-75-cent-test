"""Run the Python check, require all six Lean reports, and test a false verdict."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
NAMES = ("checkedSteps", "why", "verdict", "stagedSteps", "roundOnce", "exactly186")


def lean(*args):
    env = os.environ.copy()
    env.pop("LEAN_PATH", None)
    result = subprocess.run(
        [os.environ.get("LEAN", "lean"), *args],
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=180,
    )
    return result.returncode, result.stdout.strip()


def main():
    subprocess.run([sys.executable, "-I", "-B", "check.py"], cwd=ROOT, check=True)
    code, version = lean("--version")
    if code or not version.startswith("Lean (version 4.19.0,"):
        raise SystemExit(f"Expected Lean 4.19.0. Received {version}")
    print(version)
    flags = ("-j1", "-DwarningAsError=true")
    code, log = lean(*flags, "Threshold.lean")
    expected = [f"'Threshold.{name}' does not depend on any axioms" for name in NAMES]
    if code or log.splitlines() != expected:
        raise SystemExit(f"Proof or axiom check failed.\n{log}")
    print(log)

    # Only change the right-hand verdict. Omit the unrelated census for speed.
    source = (ROOT / "Threshold.lean").read_text(encoding="utf-8")
    prefix, marker, _ = source.partition("-- Separate example:")
    target = "accepts (right a b c) = false"
    false_claim = "accepts (right a b c) = true"
    if not marker or prefix.count(target) != 1:
        raise SystemExit("Cannot locate the negative control")
    with tempfile.TemporaryDirectory() as tmp:
        file = Path(tmp) / "FalseVerdict.lean"
        file.write_text(
            prefix.replace(target, false_claim) + "\nend Threshold\n", encoding="utf-8"
        )
        code, error = lean(*flags, str(file))
    if (
        code != 1
        or "tactic 'decide' proved that the proposition" not in error
        or false_claim not in error
        or "is false" not in error
    ):
        raise SystemExit(f"Missing the expected rejection.\n{error}")
    print("PASS. Lean rejected the claim that both groupings pass.")


if __name__ == "__main__":
    main()
