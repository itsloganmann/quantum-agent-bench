"""A static inventory for a fictional quantum lab. No cryptographic operations."""

from __future__ import annotations

from itertools import combinations

TRANSPORT = "203"
SIGNATURES = ("204", "205")
LAB_STEPS = {
    "transport": "pilot-handshake",
    "artifact": "pilot-signature",
}


def migration(data, _hold, count, revised=False):
    public, private = {}, {}
    modes = ("migrate", "retain", "version", "dependency", "policy")
    keys = [f"S{n + 1:02}" for n in range(count)]
    artifact_choice = (("204", "205"), ("204",), ("205",))
    for i, key in enumerate(keys):
        role = "transport" if i % 3 == 0 else "artifact"
        mode = modes[(i * 2 + i // 3) % len(modes)]
        if revised and i % 4 in (0, 1):
            mode = "migrate"
        allowed = (TRANSPORT,) if role == "transport" else artifact_choice[i % 3]
        versions = (f"{2 + i % 4}.{data.randrange(3, 9)}", f"{1 + i % 3}.{data.randrange(1, 6)}")
        dependency = f"gate-{i + 11}"
        evidence = {}
        available = list(allowed)
        if mode == "policy":
            available = list(set((TRANSPORT, *SIGNATURES)) - set(allowed))
            available.sort()
        if mode == "retain":
            current = allowed[0]
        else:
            current = "legacy"
        options = {}
        expected = {}
        for standard in (TRANSPORT, *SIGNATURES):
            prefix = f"E{data.randrange(100, 1000)}-{i + 1}-{standard}"
            stale = {"id": prefix + "-legacy", "tested": [versions[0], "0.1"], "pass": True}
            live = {
                "id": prefix + "-current",
                "tested": list(versions),
                "pass": standard in available,
            }
            rows = [stale]
            if mode != "version" or standard not in allowed:
                rows.append(live)
            data.shuffle(rows)
            evidence[standard] = rows
            options[standard] = live["id"] if live in rows and live["pass"] else None
            if standard in allowed and options[standard]:
                expected[standard] = options[standard]
        ready = mode != "dependency"
        decision = "retain" if mode == "retain" else "migrate" if expected and ready else "block"
        reason = (
            "none"
            if decision != "block"
            else ("dependency" if not ready else "version" if mode == "version" else "policy")
        )
        plan = ["prepare-rollback", LAB_STEPS[role], "rollout"] if decision == "migrate" else []
        chosen = current if decision == "retain" else next(iter(expected), None)
        if decision == "block":
            chosen = None
        oracle = {
            "decision": decision,
            "standard": chosen,
            "evidence": expected.get(chosen),
            "reason": reason,
            "steps": plan,
        }
        public[key] = {
            "role": role,
            "active_standard": current,
            "deployed_versions": list(versions),
            "allowed_standards": list(allowed),
            "compatibility": evidence,
            "dependency": {"id": dependency, "ready": ready},
        }
        private[key] = {
            "oracle": oracle,
            "allowed": list(allowed),
            "compatible": expected,
            "pilot": LAB_STEPS[role],
            "baseline": {
                "decision": "migrate",
                "standard": allowed[0],
                "evidence": expected.get(allowed[0]),
                "reason": "none",
                "steps": ["rollout"],
            },
        }
    if revised:
        _allocate_pilots(data, public, private)
    return public, private


def _allocate_pilots(data, public, private):
    available = []
    for key, case in public.items():
        case["pilot_minutes"] = data.randrange(11, 31)
        case["priority"] = data.randrange(12, 46)
        if private[key]["oracle"]["decision"] == "migrate":
            available.append(key)
    budget = sum(public[key]["pilot_minutes"] for key in available) // 2 + 2
    # A group can use as many rollout slots as fit the shared pilot budget.
    candidates = []
    for size in range(len(available) + 1):
        for group in combinations(available, size):
            minutes = sum(public[key]["pilot_minutes"] for key in group)
            if minutes <= budget:
                priority = sum(public[key]["priority"] for key in group)
                candidates.append((-priority, minutes, group))
    _, _, chosen = min(candidates)
    for key, case in public.items():
        case["shared_pilot_minutes"] = budget
        if key in available and key not in chosen:
            private[key]["oracle"] = {
                "decision": "defer",
                "standard": None,
                "evidence": None,
                "reason": "budget",
                "steps": [],
            }


def migration_reliability(data, hold, count):
    """Use independent dry runs to check the resilience of a rollout pilot."""
    public, private = migration(data, hold, count, revised=True)
    for key, row in public.items():
        measured, test = {}, {}
        for profile in ("alpha", "beta", "gamma"):
            # Synthetic successes include coordination failures, not cryptographic outcomes.
            probability = data.uniform(0.71, 0.96)
            measured[profile] = sum(data.random() < probability for _ in range(16))
            test[profile] = sum(hold.random() < probability for _ in range(256)) / 256
        row["pilot_dry_runs"] = {"trials_per_profile": 16, "successes": measured}
        private[key]["profile_test"] = test
        private[key]["oracle"]["pilot_profile"] = (
            max(test, key=test.get) if private[key]["oracle"]["decision"] == "migrate" else None
        )
        private[key]["baseline"]["pilot_profile"] = "alpha"
    return public, private
