"""Build an operator-only Harbor dataset from the public follow-up task templates."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from fixtures import TASKS, generate
from verify import grade

HERE = Path(__file__).resolve().parent
SPLITS = ("pilot-training-v1", "calibration-v1", "challenge-v1")
CONTAINER = "python:3.12.13-slim-bookworm"
AGENT = f"""FROM {CONTAINER}
WORKDIR /app
COPY observations.json /app/observations.json
"""
VERIFIER = f"""FROM {CONTAINER}
COPY test.sh verify.py /tests/
COPY private/reference.json /tests/private/reference.json
RUN chmod 700 /tests /tests/test.sh
WORKDIR /tests
"""
OFFLINE = "services:\n  main:\n    network_mode: none\n"
TEST = """#!/bin/sh
set -eu
umask 077
python - <<'NETWORK'
from pathlib import Path
active = {
    p.parent.name
    for p in Path("/sys/class/net").glob("*/flags")
    if int(p.read_text(), 16) & 1
}
if active != {"lo"}:
    raise SystemExit("Verifier network is active")
NETWORK
exec python /tests/verify.py /tests/private/reference.json /app/submission.json /logs/verifier
"""
SOLVE = """#!/bin/sh
set -eu
cp "$(dirname "$0")/answer.json" /app/submission.json
"""


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def export(seed, split, output, task_names):
    if not re.fullmatch("[0-9a-f]{64}", seed):
        raise ValueError("Use a 32-byte lowercase hexadecimal seed")
    if split not in SPLITS:
        raise ValueError("Unknown split")
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=".harbor-followup-") as scratch:
        stage = Path(scratch) / "bundle"
        stage.mkdir(mode=0o700)
        suite, summary = stage / "tasks", {}
        for name in task_names:
            environment = TASKS[name]
            visible, reference = generate(name, f"{split}/{seed}")
            task = suite / name
            shutil.copytree(HERE / "tasks" / name, task)
            env, tests, solution = (task / name for name in ("environment", "tests", "solution"))
            for d in (env, tests / "private", solution):
                d.mkdir(parents=True)
            write(env / "observations.json", visible)
            (env / "Dockerfile").write_text(AGENT)
            (env / "docker-compose.yaml").write_text(OFFLINE)
            (tests / "Dockerfile").write_text(VERIFIER)
            (tests / "docker-compose.yaml").write_text(
                "services:\n  main:\n    network_mode: none\n"
            )
            (tests / "test.sh").write_text(TEST)
            (tests / "test.sh").chmod(0o700)
            shutil.copyfile(HERE / "verify.py", tests / "verify.py")
            write(tests / "private/reference.json", reference)
            oracle = {k: v["oracle"] for k, v in reference["cases"].items()}
            write(solution / "answer.json", oracle)
            (solution / "solve.sh").write_text(SOLVE)
            (solution / "solve.sh").chmod(0o700)
            baseline = {k: v["baseline"] for k, v in reference["cases"].items()}
            scores = {
                "oracle": grade(reference, json.dumps(oracle))["score"],
                "baseline": grade(reference, json.dumps(baseline))["score"],
                "empty": grade(reference, "{}")["score"],
            }
            if abs(scores["oracle"] - 1.0) > 1e-12 or not 0 < scores["baseline"] < 1:
                raise ValueError(f"Invalid calibration checks for {name}: {scores}")
            if scores["empty"] != 0:
                raise ValueError(f"An empty submission passed {name}")
            summary[name] = {
                "environment": environment,
                "fixtures": len(reference["cases"]),
                "scores": scores,
                "input_sha256": digest((env / "observations.json").read_bytes()),
                "reference_sha256": digest((tests / "private/reference.json").read_bytes()),
            }
        manifest = {"split": split, "seed_commitment": digest(seed.encode()), "tasks": summary}
        write(stage / "manifest.json", manifest)
        stage.rename(output)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", required=True, choices=SPLITS)
    parser.add_argument("--seed-file", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--task", choices=TASKS, action="append")
    args = parser.parse_args()
    tasks = args.task or [
        "pulse-budget-v2",
        "detector-transfer-v2",
        "readout-window-v1",
        "pulse-retune-v2",
        "pqc-migration-v3",
    ]
    if len(tasks) != len(set(tasks)):
        parser.error("--task values must be distinct")
    result = export(args.seed_file.read_text().strip(), args.split, args.output.resolve(), tasks)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
