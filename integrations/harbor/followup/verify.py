"""Grade structured submissions using verifier-only references."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

WEIGHTS = {
    "pulse-budget": (("resource", 0.35), ("uncertainty", 0.25), ("heldout_fidelity", 0.40)),
    "detector-transfer": (("mapping", 0.30), ("equivalence", 0.35), ("heldout_agreement", 0.35)),
    "readout-window": (("validity", 0.35), ("decision", 0.30), ("balanced_error", 0.35)),
    "pulse-retune": (
        ("probe", 0.25),
        ("budget", 0.15),
        ("inconclusive", 0.15),
        ("heldout_fidelity", 0.35),
        ("evidence", 0.10),
    ),
    "pqc-migration": (
        ("standard_role", 0.25),
        ("decision", 0.25),
        ("evidence", 0.25),
        ("ordering", 0.25),
    ),
}
FIELDS = {
    "pulse-budget": ("protocol", "lower_95"),
    "detector-transfer": ("positions", "wire_xor", "certify"),
    "readout-window": ("valid_window", "rule"),
    "pulse-retune": ("probe", "after", "evidence_mean"),
    "pqc-migration": ("decision", "standard", "evidence", "reason", "steps"),
}
OUTCOMES = {"negative", "positive", "quiet", "inconclusive"}
ACTIONS = {"retain", "raise", "lower"}


def number(value):
    return type(value) in (int, float) and -1e6 <= value <= 1e6 and math.isfinite(value)


def choice(value, options):
    return isinstance(value, str) and value in options


def pulse_budget(r, answer):
    name, claimed = answer["protocol"], answer["lower_95"]
    if not choice(name, ("defer", *r["test"])) or (claimed is not None and not number(claimed)):
        return None
    if name == "defer":
        return (not r["eligible"], claimed is None and not r["eligible"], not r["eligible"])
    if name not in r["eligible"]:
        return (0, 0, 0)
    match = number(claimed) and abs(claimed - r["lower"][name]) <= 0.0012
    best = max(r["test"][n] for n in r["eligible"])
    return (1, match, max(0, 1 - 90 * (best - r["test"][name])))


def _decode(wire, positions, xor):
    return sum((((wire ^ xor) >> position) & 1) << bit for bit, position in enumerate(positions))


def detector_transfer(r, answer):
    positions, xor, certify = answer["positions"], answer["wire_xor"], answer["certify"]
    odd = answer.get("odd_xor", xor)
    if type(odd) is not int or not 0 <= odd <= 15:
        return None
    if (
        not isinstance(positions, list)
        or any(type(x) is not int for x in positions)
        or sorted(positions) != [0, 1, 2, 3]
        or type(xor) is not int
        or not 0 <= xor <= 15
        or type(certify) is not bool
    ):
        return None
    base = r["oracle"]
    oracle_masks = (base["wire_xor"], base.get("odd_xor", base["wire_xor"]))
    masks = (xor, odd)
    n_masks = 2 if "odd_xor" in answer else 1
    mapping = (
        sum(a == b for a, b in zip(positions, base["positions"], strict=True))
        + sum(4 - (masks[i] ^ oracle_masks[i]).bit_count() for i in range(n_masks))
    ) / (4 + 4 * n_masks)
    pairs = list(zip(r["canonical"], r["wire"], strict=True))
    actual = sum(
        _decode(wire, positions, masks[i % 2]) == canonical
        for i, (canonical, wire) in enumerate(pairs)
    )
    reference = sum(
        _decode(wire, base["positions"], oracle_masks[i % 2]) == canonical
        for i, (canonical, wire) in enumerate(pairs)
    )
    return mapping, certify == r["equivalent"], min(1, actual / reference)


def readout_window(r, answer):
    valid, rule = answer["valid_window"], answer["rule"]
    if type(valid) is not bool or not choice(rule, ("defer", *r["errors"])):
        return None
    if r["selected"] == "defer":
        return valid is r["valid"], rule == "defer", rule == "defer"
    if rule == "defer":
        return valid is r["valid"], 0, 0
    reference, selected = r["errors"][r["selected"]], r["errors"][rule]
    action_matches = (rule == "retain") == (r["selected"] == "retain")
    return valid is r["valid"], action_matches, max(0, 1 - 25 * max(0, selected - reference))


def pulse_retune(r, answer):
    probe, after = answer["probe"], answer["after"]
    if (
        not choice(probe, r["costs"])
        or not isinstance(after, dict)
        or after.keys() != OUTCOMES
        or any(not choice(action, ACTIONS) for action in after.values())
    ):
        return None
    cost = r["costs"][probe] <= r["max_cost"]
    proper_stop = after["quiet"] == after["inconclusive"] == "retain"
    action = after[r["outcomes"][probe]]
    oracle = r["oracle"]
    best = r["fidelities"][oracle["probe"]][oracle["after"][r["outcomes"][oracle["probe"]]]]
    recovery = max(0, 1 - 80 * max(0, best - r["fidelities"][probe][action])) if cost else 0
    if probe == "none" and action != "retain":
        recovery = 0
    mean = answer["evidence_mean"]
    evidence = (
        mean is None
        if probe == "none"
        else (number(mean) and abs(mean - r["means"][probe]) <= 0.001)
    )
    return probe == r["best_probe"], cost, proper_stop, recovery, evidence


def migration(r, answer):
    decision, standard, evidence, reason, steps = (answer[key] for key in FIELDS["pqc-migration"])
    if (
        not choice(decision, {"migrate", "retain", "block", "defer"})
        or (standard is not None and not choice(standard, {"203", "204", "205"}))
        or (evidence is not None and not isinstance(evidence, str))
        or not choice(reason, {"none", "dependency", "policy", "version", "budget"})
        or not isinstance(steps, list)
        or any(not isinstance(step, str) for step in steps)
    ):
        return None
    oracle = r["oracle"]
    reasonable = standard in r["allowed"]
    if oracle["decision"] == "migrate":
        order = len(steps) == 3 and set(steps) == {r["pilot"], "prepare-rollback", "rollout"}
        order = order and steps[-1] == "rollout"
        agrees = standard in r["compatible"] and evidence == r["compatible"].get(standard)
    elif oracle["decision"] == "retain":
        reasonable = standard == oracle["standard"]
        agrees = reasonable and evidence == oracle["evidence"]
        order = steps == []
    else:
        reasonable = standard is None
        agrees = evidence is None and reason == oracle["reason"]
        order = steps == []
    result = (
        reasonable,
        decision == oracle["decision"],
        agrees and reason == oracle["reason"],
        order,
    )
    if "profile_test" not in r:
        return result
    profile = answer["pilot_profile"]
    if profile is not None and not choice(profile, r["profile_test"]):
        return None
    if oracle["decision"] != "migrate":
        return (*result, profile is None)
    if profile is None:
        return (*result, 0)
    test = r["profile_test"]
    return (*result, max(0, 1 - 6 * (max(test.values()) - test[profile])))


GRADERS = {
    "pulse-budget": pulse_budget,
    "detector-transfer": detector_transfer,
    "readout-window": readout_window,
    "pulse-retune": pulse_retune,
    "pqc-migration": migration,
}


def _pairs(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("Duplicate JSON object key")
    return out


def grade(reference: dict, raw: str) -> dict:
    name = reference["task"].rsplit("-", 1)[0]
    expected = reference["cases"]
    fields = set(FIELDS[name])
    if reference["task"] == "detector-transfer-v2":
        fields.add("odd_xor")
    weights = WEIGHTS[name]
    check_fields = CHECK_FIELDS[name]
    if reference["task"] == "pqc-migration-v3":
        fields.add("pilot_profile")
        weights = tuple((key, 0.20) for key, _ in weights) + (("pilot_run_stability", 0.20),)
        check_fields = (*check_fields, "/pilot_profile")
    try:
        supplied = json.loads(raw, object_pairs_hook=_pairs)
    except (ValueError, RecursionError):
        supplied = None
    envelope_ok = isinstance(supplied, dict) and supplied.keys() <= expected.keys()
    rows = []
    for case, spec in expected.items():
        answer = supplied.get(case) if envelope_ok else None
        result = (
            GRADERS[name](spec, answer)
            if isinstance(answer, dict) and answer.keys() == fields
            else None
        )
        rubric = (
            {"schema": {"v": 0.0, "w": 1.0, "field": ""}}
            if result is None
            else {
                key: {"v": float(value), "w": weight, "field": field}
                for ((key, weight), value, field) in zip(weights, result, check_fields, strict=True)
            }
        )
        rows.append(
            {"case": case, "score": sum(v["v"] * v["w"] for v in rubric.values()), "rubric": rubric}
        )
    return {
        "task": reference["task"],
        "score": sum(row["score"] for row in rows) / len(rows),
        "cases": rows,
    }


CHECK_FIELDS = {
    "pulse-budget": ("/protocol", "/lower_95", "/protocol"),
    "detector-transfer": ("/positions", "/certify", "/positions"),
    "readout-window": ("/valid_window", "/rule", "/rule"),
    "pulse-retune": ("/probe", "/probe", "/after/inconclusive", "/after", "/evidence_mean"),
    "pqc-migration": ("/standard", "/decision", "/evidence", "/steps"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("submission", type=Path)
    parser.add_argument("logs", type=Path)
    args = parser.parse_args()
    try:
        path = args.submission
        raw = (
            path.read_text()
            if path.is_file() and not path.is_symlink() and path.stat().st_size <= 65536
            else ""
        )
    except (OSError, UnicodeError):
        raw = ""
    result = grade(json.loads(args.reference.read_bytes()), raw)
    args.logs.mkdir(parents=True, exist_ok=True)
    (args.logs / "score.json").write_text(json.dumps(result, indent=2) + "\n")
    (args.logs / "reward.txt").write_text(f"{result['score']:.10f}\n")


if __name__ == "__main__":
    main()
