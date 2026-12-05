from __future__ import annotations

import importlib
import json
from pathlib import Path

import pytest

HARNESS = Path(__file__).resolve().parents[1] / "integrations/harbor/followup"
SEED = "7b" * 32


@pytest.fixture
def harness(monkeypatch):
    monkeypatch.syspath_prepend(str(HARNESS))
    return tuple(importlib.import_module(n) for n in ("fixtures", "verify", "export"))


def solutions(reference):
    return {key: case["oracle"] for key, case in reference["cases"].items()}


def test_reference_scores_and_distinct_observations(harness):
    fixtures, verifier, _ = harness
    for task in fixtures.TASKS:
        visible, truth = fixtures.generate(task, "calibration-v1/" + SEED)
        assert fixtures.generate(task, "calibration-v1/" + SEED) == (visible, truth)
        other, _ = fixtures.generate(task, "challenge-v1/" + SEED)
        assert other != visible
        assert verifier.grade(truth, json.dumps(solutions(truth)))["score"] == pytest.approx(1)
        baseline = {key: case["baseline"] for key, case in truth["cases"].items()}
        assert 0 < verifier.grade(truth, json.dumps(baseline))["score"] < 1
        assert verifier.grade(truth, "{}")["score"] == 0
        assert verifier.grade(truth, '{"duplicate":{},"duplicate":{}}')["score"] == 0


def test_packaging_keeps_verifier_assets_out_of_agent_context(harness, tmp_path):
    _, _, exporter = harness
    dest = tmp_path / "bundle"
    names = [
        "pulse-budget-v2",
        "detector-transfer-v2",
        "readout-window-v1",
        "pulse-retune-v2",
        "pqc-migration-v2",
    ]
    manifest = exporter.export(SEED, "pilot-training-v1", dest, names)
    assert set(manifest["tasks"]) == set(names)
    for name in names:
        task = dest / "tasks" / name
        env = task / "environment"
        assert {f.name for f in env.iterdir()} == {
            "Dockerfile",
            "docker-compose.yaml",
            "observations.json",
        }
        assert "private" not in (env / "Dockerfile").read_text()
        assert "network_mode: none" in (env / "docker-compose.yaml").read_text()
        assert (task / "tests/private/reference.json").is_file()
        assert (task / "solution/answer.json").is_file()
    with pytest.raises(FileExistsError):
        exporter.export(SEED, "pilot-training-v1", dest, names)


@pytest.mark.parametrize(
    ("name", "field", "value", "check", "eligible"),
    [
        ("pulse-budget-v2", "lower_95", 0, "uncertainty", "protocol"),
        ("detector-transfer-v2", "certify", True, "equivalence", None),
        ("readout-window-v1", "rule", "view-a", "decision", None),
        (
            "pulse-retune-v2",
            "after",
            {"negative": "raise", "positive": "lower", "quiet": "retain", "inconclusive": "raise"},
            "inconclusive",
            None,
        ),
        (
            "pqc-migration-v2",
            "steps",
            ["rollout", "prepare-rollback", "pilot-handshake"],
            "ordering",
            "decision",
        ),
    ],
)
def test_deliberate_mistakes_lose_credit(harness, name, field, value, check, eligible):
    fixtures, verifier, _ = harness
    _, truth = fixtures.generate(name, "calibration-v1/" + SEED)
    answers = solutions(truth)
    if eligible == "protocol":
        case = next(k for k, row in answers.items() if row[eligible] != "defer")
    elif eligible == "decision":
        case = next(k for k, row in answers.items() if row[eligible] == "migrate")
    elif name == "readout-window-v1":
        case = next(k for k, row in answers.items() if not row["valid_window"])
    else:
        case = next(k for k, row in answers.items() if row[field] != value)
    answers[case] = {**answers[case], field: value}
    result = verifier.grade(truth, json.dumps(answers))
    row = next(row for row in result["cases"] if row["case"] == case)
    assert row["rubric"][check]["v"] < 1
    assert 0 < result["score"] < 1
