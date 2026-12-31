#!/usr/bin/env python3
"""Build and run the BloodTest native evaluation binary against held-out cases.

Usage:
    python3 evals/run.py [path/to/cases.json]

Exit code 0 when the eval binary reports pass_rate_bps >= 9000, 1 otherwise.
"""
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
EVAL_DIR = ROOT / "evals"
BINARY = EVAL_DIR / "eval_app"
CASES = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else EVAL_DIR / "cases.json"
ENTRY = "blood_test.eval_app.main"
THRESHOLD_BPS = 9000


def build_env() -> dict:
    env = dict(os.environ)
    home = pathlib.Path.home()
    extra = [str(home / ".local" / "clang18" / "bin"), str(home / ".blood" / "bin")]
    env["PATH"] = os.pathsep.join(extra + [env.get("PATH", "")])
    if "BLOOD_TOOLCHAIN" not in env and (home / ".blood" / "toolchains").is_dir():
        env["BLOOD_TOOLCHAIN"] = "local"
    return env


def build() -> None:
    result = subprocess.run(
        ["blood", "build", ENTRY, "-o", str(BINARY)],
        cwd=ROOT,
        env=build_env(),
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        sys.stderr.write(result.stdout + result.stderr)
        raise SystemExit(f"eval build failed with exit code {result.returncode}")


def main() -> int:
    build()
    result = subprocess.run(
        [str(BINARY), str(CASES)],
        cwd=ROOT,
        env=build_env(),
        text=True,
        capture_output=True,
        timeout=120,
    )
    report = json.loads(result.stdout)
    total = report["total"]
    passed = report["passed"]
    bps = report["pass_rate_bps"]
    print(f"eval: {passed}/{total} cases passed, pass_rate_bps={bps}, failed_ids={report['failed_ids']}")
    if result.returncode != 0:
        raise SystemExit(f"eval binary exited {result.returncode} (below threshold {THRESHOLD_BPS} bps)")
    assert bps >= THRESHOLD_BPS, f"pass_rate_bps {bps} below {THRESHOLD_BPS}"
    assert passed + report["failed"] == total, report
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
