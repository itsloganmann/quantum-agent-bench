"""Synthetic engineering observations and independently seeded verifier evidence."""

from __future__ import annotations

import hashlib
import math
import random
import statistics

from migration import migration, migration_reliability

TASKS = {
    "pulse-budget-v1": "control-pulses",
    "detector-transfer-v1": "error-correction",
    "readout-window-v1": "readout",
    "pulse-retune-v1": "control-pulses",
    "pqc-migration-v1": "pqc-readiness",
    "pulse-budget-v2": "control-pulses",
    "detector-transfer-v2": "error-correction",
    "pulse-retune-v2": "control-pulses",
    "pqc-migration-v2": "pqc-readiness",
    "pqc-migration-v3": "pqc-readiness",
}


def rng(seed: str, name: str) -> random.Random:
    return random.Random(hashlib.sha256(f"{seed}/{name}".encode()).digest())


def probability(angle: float) -> float:
    # Average gate fidelity of a one-qubit over-rotation about a fixed axis.
    return 1 - (2 / 3) * math.sin(angle / 2) ** 2


def shots(p: float, n: int, randomizer: random.Random) -> int:
    return sum(randomizer.random() < p for _ in range(n))


def lower_bound(good: int, n: int) -> float:
    p, z = good / n, 1.95996398454
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (
        1 + z * z / n
    )


def pulse_budget(data: random.Random, hold: random.Random, count: int, revised=False) -> tuple:
    public, private = {}, {}
    for i in range(count):
        case = f"B{i + 1:02}"
        min_shots = (96, 128, 160, 224)[i % 4]
        time_limit = (105, 145, 205, 165)[(i // 2) % 4]
        fidelity = (0.935, 0.948, 0.963, 0.975)[i % 4]
        if revised:
            min_shots = (96, 128, 160, 224, 352, 144)[i % 6]
            time_limit = (181, 224, 257, 218, 170, 232)[i % 6]
            fidelity = (0.917, 0.936, 0.947, 0.925, 0.963, 0.936)[i % 6]
        entries, measured, test = {}, {}, {}
        for j, name in enumerate(("short", "local", "refined", "wide")):
            n = (96, 144, 224, 384)[j]
            total = (60, 98, 145, 235)[j] + data.randint(-12, 16)
            angle = (0.41, 0.31, 0.24, 0.16)[j] + data.uniform(-0.10, 0.10)
            if revised:
                n = (128, 192, 256, 352)[j]
                total = (72, 110, 148, 218)[j] + data.randint(-8, 10)
                # Similar trial success rates are realistic when search has reached a plateau.
                angle = (0.30, 0.255, 0.235, 0.235)[j] + data.uniform(-0.105, 0.105)
            p = probability(angle)
            success = shots(p, n, data)
            lb = lower_bound(success, n)
            entries[name] = {
                "search_size": (2, 4, 8, 16)[j],
                "milliseconds": total,
                "shots": n,
                "successes": success,
            }
            measured[name] = lb
            test[name] = shots(p, 4096, hold) / 4096
        allowed = [
            name
            for name, row in entries.items()
            if row["milliseconds"] <= time_limit
            and row["shots"] >= min_shots
            and measured[name] >= fidelity
        ]
        best = max(allowed, key=test.get) if allowed else "defer"
        baseline = (
            min(allowed, key=lambda name: entries[name]["milliseconds"]) if allowed else "defer"
        )
        public[case] = {
            "max_ms": time_limit,
            "min_shots": min_shots,
            "min_lower_95": fidelity,
            "protocols": entries,
        }
        private[case] = {"eligible": allowed, "lower": measured, "test": test}
        private[case]["oracle"] = {"protocol": best, "lower_95": measured.get(best)}
        private[case]["baseline"] = {"protocol": baseline, "lower_95": None}
    return public, private


def _detectors(rng: random.Random, n: int) -> list[int]:
    import stim

    circuit = stim.Circuit.generated(
        "surface_code:rotated_memory_z",
        distance=3,
        rounds=3,
        after_clifford_depolarization=0.025,
        before_measure_flip_probability=0.03,
    )
    block = circuit.compile_detector_sampler(seed=rng.randrange(1, 2**63)).sample(n)
    columns = (2, 5, 9, 12)
    return [sum(int(row[column]) << bit for bit, column in enumerate(columns)) for row in block]


def _encode(row: int, source: list[int], xor: int) -> int:
    return sum(((row >> bit) & 1) << pos for bit, pos in enumerate(source)) ^ xor


def _wire_rows(canonical: list[int], source: list[int], masks: tuple, bad: bool) -> list[int]:
    b = [_encode(row, source, masks[i % 2]) for i, row in enumerate(canonical)]
    if bad:
        # Permute one detector among shots. This preserves its marginal, not its joint events.
        bit = 1 << source[2]
        rotated = b[1:] + b[:1]
        b = [(row & ~bit) | (next_row & bit) for row, next_row in zip(b, rotated, strict=True)]
    return b


def detector_transfer(data: random.Random, hold: random.Random, count: int, revised=False) -> tuple:
    public, private = {}, {}
    for i in range(count):
        case = f"D{i + 1:02}"
        source = data.sample(range(4), 4)
        xor = data.randrange(16)
        other = data.randrange(16) if revised else xor
        masks = (xor, other)
        bad = i % 4 in (1, 3)
        train, test = _detectors(data, 26 if revised else 36), _detectors(hold, 768)
        public[case] = {
            "canonical": "".join(f"{row:x}" for row in train),
            "wire": "".join(f"{row:x}" for row in _wire_rows(train, source, masks, bad)),
        }
        private[case] = {
            "canonical": test,
            "wire": _wire_rows(test, source, masks, bad),
            "equivalent": not bad,
            "oracle": {"positions": source, "wire_xor": xor, "certify": not bad},
            "baseline": {"positions": [0, 1, 2, 3], "wire_xor": 0, "certify": False},
        }
        if revised:
            private[case]["oracle"]["odd_xor"] = other
            private[case]["baseline"]["odd_xor"] = 0
    return public, private


def readout_window(data: random.Random, hold: random.Random, count: int) -> tuple:
    public, private = {}, {}
    for i in range(count):
        case = f"R{i + 1:02}"
        center = (0.0, 0.30, -0.53, 0.46, 0.08, -0.37, 0.63, -0.10)[i % 8]
        noise = (0.40, 0.56, 0.525, 0.78, 0.61, 0.48, 0.67, 0.455)[i % 8]
        other_offset = (0.0, -0.08, 0.15, -0.29, 0.12, -0.14, 0.25, 0.04)[i % 8]
        train = {}
        thresholds = {"retain": 0.0}
        for name, offset in (("view-a", 0), ("view-b", other_offset)):
            sample = [
                [data.gauss(center + offset + mean, noise) for _ in range(40)]
                for mean in (-1.0, 1.0)
            ]
            means = [statistics.mean(group) for group in sample]
            pooled = math.sqrt(sum(statistics.variance(group) for group in sample) / 2)
            train[name] = {
                "means": [round(m, 4) for m in means],
                "noise_sd": round(pooled, 4),
                "shots_per_state": 40,
            }
            thresholds[name] = round(sum(train[name]["means"]) / 2, 4)
        samples = [[hold.gauss(center + mean, noise) for _ in range(2048)] for mean in (-1, 1)]
        errors = {
            name: (sum(x >= limit for x in samples[0]) + sum(x < limit for x in samples[1])) / 4096
            for name, limit in thresholds.items()
        }
        valid = noise <= 0.60 and abs(other_offset) <= 0.16
        best = min(errors, key=errors.get)
        best = (
            "defer"
            if not valid
            else (best if errors[best] + 0.008 < errors["retain"] else "retain")
        )
        public[case] = {
            "views": train,
            "nominal_threshold": 0.0,
            "noise_ceiling": 0.60,
            "agreement_ceiling": 0.16,
            "minimum_error_improvement": 0.008,
        }
        private[case] = {
            "valid": valid,
            "errors": errors,
            "selected": best,
            "oracle": {"valid_window": valid, "rule": best},
            "baseline": {"valid_window": True, "rule": "retain"},
        }
    return public, private


def pulse_retune(data: random.Random, hold: random.Random, count: int, revised=False) -> tuple:
    public, private = {}, {}
    for i in range(count):
        case = f"T{i + 1:02}"
        kind = ("none", "phase", "amplitude", "phase", "amplitude", "phase", "none", "amplitude")[
            i % 8
        ]
        sign = (-1, 1)[(i // 2) % 2]
        drift = sign * (0.31 + 0.032 * (i % 5)) if kind != "none" else 0.0
        sensitivities = {
            "phase": 0.8 + data.uniform(-0.1, 0.1),
            "amplitude": 0.8 + data.uniform(-0.1, 0.1),
        }
        cross_talk = 0.69 if revised else 0.0
        traces = {}
        for probe, gain in sensitivities.items():
            mean = drift * gain * (1 if probe == kind else cross_talk)
            traces[probe] = [
                round(data.gauss(mean, 0.21 if revised else 0.19), 3) for _ in range(5)
            ]
        costs = {"phase": data.randint(2, 5), "amplitude": data.randint(2, 5), "none": 0}
        max_cost = costs[kind] if kind != "none" else min(costs["phase"], costs["amplitude"])
        outcomes = {
            p: (
                "inconclusive"
                if p == "none"
                else "quiet"
                if p != kind
                else ("positive" if sign > 0 else "negative")
            )
            for p in costs
        }
        if i % 8 == 5:
            outcomes[kind] = "inconclusive"
        adjustments = {"retain": 0, "raise": 0.38, "lower": -0.38}
        off_axis = {"phase": 0.0, "amplitude": 0.0}
        if kind != "none":
            off_axis[kind] = drift
        hold_jitter = [(hold.gauss(0, 0.018), hold.gauss(0, 0.018)) for _ in range(192)]
        fidelities = {}
        for probe in costs:
            fidelities[probe] = {}
            for action, amount in adjustments.items():
                samples = []
                for phase, amplitude in hold_jitter:
                    values = [off_axis["phase"] + phase, off_axis["amplitude"] + amplitude]
                    if probe != "none":
                        values[("phase", "amplitude").index(probe)] += amount
                    samples.append(probability(math.hypot(*values)))
                fidelities[probe][action] = statistics.mean(samples)
        plan = {
            "negative": "raise",
            "positive": "lower",
            "quiet": "retain",
            "inconclusive": "retain",
        }
        best_probe = kind
        public[case] = {
            "signed_residual_traces": traces,
            "probe_cost": costs,
            "max_cost": max_cost,
            "correction_angle": 0.38,
            **({"other_axis_fraction": cross_talk} if revised else {}),
        }
        private[case] = {
            "outcomes": outcomes,
            "costs": costs,
            "max_cost": max_cost,
            "fidelities": fidelities,
            "best_probe": best_probe,
            "means": {p: statistics.mean(v) for p, v in traces.items()},
            "oracle": {
                "probe": best_probe,
                "after": plan,
                "evidence_mean": statistics.mean(traces[best_probe])
                if best_probe != "none"
                else None,
            },
            "baseline": {
                "probe": "phase",
                "after": plan,
                "evidence_mean": statistics.mean(traces["phase"]),
            },
        }
    return public, private


def generate(task: str, seed: str, count: int = 8) -> tuple[dict, dict]:
    name = task.rsplit("-", 1)[0]
    generator = {
        "pulse-budget": pulse_budget,
        "detector-transfer": detector_transfer,
        "readout-window": readout_window,
        "pulse-retune": pulse_retune,
        "pqc-migration": migration,
    }[name]
    cases = 12 if name == "pqc-migration" else count
    revised = task.endswith("-v2")
    if task == "pqc-migration-v3":
        generator, cases = migration_reliability, 20
    if revised:
        cases = 20 if name == "pqc-migration" else 12
    visible, private = generator(
        rng(seed, task + "/observations"),
        rng(seed, task + "/verification"),
        cases,
        **({"revised": True} if revised else {}),
    )
    return {"task": task, "cases": visible}, {"task": task, "cases": private}
