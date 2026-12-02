from __future__ import annotations

import hashlib
import json
import os
import re
from collections import deque
from collections.abc import Iterable, Iterator
from math import isclose
from pathlib import Path
from tempfile import NamedTemporaryFile

PRIVATE = re.compile(
    r"(?:credential|authorization|bearer\s|api[_ -]?key|[a-z0-9_-]*token[ =:]|/users/|\.env\b)",
    re.I,
)


def check(kind: str, title: str, result: str, check_id: str | None = None) -> dict:
    return {"id": check_id or kind, "kind": kind, "title": title, "result": result}


def metric(value, label: str) -> str:
    return f"{label} {value:.3f}." if value is not None else ""


def diagnosis_checks(score: dict) -> list[dict]:
    diagnosis = score.get("diagnosis") or {}
    report = score.get("parsed_report")
    if diagnosis.get("diagnosis_correct") is not False or not isinstance(report, dict):
        return []

    scope = diagnosis["truth_scope"]
    reported_scope = report["report_scope"]
    stationary = diagnosis["truth_stationary"]
    reported_stationary = report["report_stationary"]
    time_ok = reported_stationary == stationary
    moving = scope == "moving"
    scope_ok = reported_scope == scope or (moving and reported_scope == "local" and time_ok)
    overlap = diagnosis["localization"]
    local_ok = scope not in {"local", "moving"} or (overlap is not None and overlap >= 0.5)

    checks = []
    if not scope_ok:
        detail = f"Submitted {reported_scope or 'no valid scope'}. Required {scope}."
        if moving:
            detail += " A local report also qualifies if it identifies the change over time."
        checks.append(
            check(
                "diagnosis",
                "Fault scope",
                detail,
                "diagnosis_scope",
            )
        )
    if not time_ok:
        checks.append(
            check(
                "diagnosis",
                "Change over time",
                f"Submitted stationary={str(reported_stationary).lower()}. "
                f"Required stationary={str(stationary).lower()}.",
                "diagnosis_time",
            )
        )
    if not local_ok:
        detail = (
            f"Localization overlap {overlap}."
            if overlap is not None
            else "No localization overlap was recorded."
        )
        checks.append(
            check(
                "diagnosis",
                "Affected qubits",
                f"{detail} Required at least 0.500.",
                "diagnosis_localization",
            )
        )
    if not checks:
        raise ValueError("Diagnosis components disagree with the recorded verdict")
    return checks


def check_review_path(path: Path, checks: list[dict]) -> Path:
    if any(item["id"].startswith("diagnosis_") for item in checks):
        return path.with_name(f"{path.stem}-detailed{path.suffix}")
    return path


def expand_diagnosis(checks: list[dict], details: list[dict]) -> list[dict]:
    return [
        part
        for item in checks
        for part in (details if details and item["id"] == "diagnosis" else [item])
    ]


def failed_checks(row: dict) -> list[dict]:
    if row["rule"] == "invalid_run":
        return [check("external", "External interruption or eligibility", row["status"])]
    if row["rule"] == "passed":
        if row["review"] in {"passed", "invalid_run"}:
            return []
        return [check("repair", "Review disagreement", "The frozen joint criterion passed.")]
    checks = []
    if row["diagnosis"] is False:
        detail = metric(row.get("localization"), "Localization overlap")
        checks.append(
            check("diagnosis", "Fault diagnosis", f"Diagnosis criterion failed. {detail}".strip())
        )
    if row["score_error"]:
        if row["rule"] == "out_of_budget":
            title = "Submit a scorable decoder within budget"
        else:
            title = "Submit a scorable decoder"
        checks.append(check("execution", title, "The episode finished without a scorable decoder."))
    elif row["repair_met"] is False:
        gap = metric(row.get("gap_closed"), "Nominal-gap recovery")
        drift = metric(row.get("gap_drift"), "Drift recovery")
        floor = metric(row.get("drift_floor"), "Required drift recovery")
        nominal = row.get("gap_closed")
        if row["cohort"] in {"fresh", "followup"} and (nominal is None or nominal < 0.5):
            checks.append(
                check(
                    "repair",
                    "Nominal-gap recovery",
                    f"{gap or 'No recovery value recorded.'} Required 0.500.",
                    "nominal_gap",
                )
            )
        if floor and row["gap_drift"] < row["drift_floor"]:
            checks.append(check("repair", "Drift recovery", f"{drift} {floor}", "drift_gap"))
        if row["cohort"] not in {"fresh", "followup"}:
            detail = gap or drift or "The saved repair criterion failed."
            checks.append(check("repair", "Decoder recovery", detail))
    if not checks:
        checks.append(
            check("repair", "Stored failure verdict", "No separate failed check was recorded.")
        )
    # Put the measured repair step first when the primary failure is about repair.
    if row["rule"] in {"plain_matching", "under_adapted", "nominal_unchanged", "harmful_decoder"}:
        checks.sort(key=lambda item: item["kind"] != "repair")
    return checks


def latest_excerpts(
    records: Iterable[tuple[int, str, str]], terms: dict[str, tuple[str, ...]]
) -> dict[str, list[dict]]:
    recent = {key: deque(maxlen=3) for key in terms}
    for position, role, text in records:
        for line in text.splitlines():
            if not line or PRIVATE.search(line):
                continue
            folded = line.lower()
            for key, probes in terms.items():
                offset = next((n for word in probes if (n := folded.find(word)) >= 0), None)
                if offset is None:
                    continue
                excerpt = line[max(0, offset - 100) : offset + 180].strip()
                prior = next((item for item in recent[key] if item["text"] == excerpt), None)
                if prior:
                    recent[key].remove(prior)
                recent[key].append(
                    {
                        "position": position,
                        "role": role,
                        "text": excerpt,
                        "evidence": "Related excerpt to verify",
                    }
                )
    return {key: list(reversed(entries)) for key, entries in recent.items()}


def rubric_losses(instance: dict) -> list[dict]:
    score = instance["score"]
    if score >= 1 or isclose(score, 1, rel_tol=0, abs_tol=1e-12):
        return []
    if "error" in instance:
        return [{"check": "solver_error", "value": score}]
    rubric = instance.get("rubric") or {}
    fields = []
    for name, info in rubric.items():
        if not isinstance(info, dict) or not isinstance(info.get("v"), (int, float)):
            continue
        value = info["v"]
        weight = info.get("w", 0)
        if value >= 1 or isclose(value, 1, rel_tol=0, abs_tol=1e-12):
            continue
        if weight > 0 or info.get("gate") or info.get("mult") or info.get("part"):
            fields.append(
                {
                    "check": name,
                    "value": value,
                    "weight": weight,
                    "gate": bool(info.get("gate")),
                    "multiplier": bool(info.get("mult")),
                    "component": bool(info.get("part")),
                }
            )
    return fields or [{"check": "unattributed_score_loss", "value": score}]


def verify_decision_links(
    records: Iterable[tuple[int, str, str]], links: dict, keys: set[str]
) -> dict:
    if set(links) != keys:
        raise ValueError("Review must cover every recorded failed check")
    lookup = {}
    for position, role, text in records:
        lookup.setdefault(position, []).append((role, text))
    result = {}
    for key, link in links.items():
        if set(link) != {"last_relevant", "terminal_decision", "explanation"}:
            raise ValueError("Unknown decision-link fields")
        explanation = link["explanation"]
        if not isinstance(explanation, str) or not explanation.strip():
            raise ValueError("Decision link needs an explanation or an evidence limit")
        anchors = {}
        for field in ("last_relevant", "terminal_decision"):
            anchor = link[field]
            if anchor is None:
                anchors[field] = None
                continue
            if not isinstance(anchor, dict) or set(anchor) != {"position", "quote"}:
                raise ValueError("Invalid trajectory citation")
            position, quote = anchor["position"], anchor["quote"]
            if type(position) is not int or not isinstance(quote, str) or not quote.strip():
                raise ValueError("Trajectory citation must identify a line and literal excerpt")
            matches = [role for role, text in lookup.get(position, []) if quote in text]
            if not matches:
                raise ValueError("Trajectory citation does not appear at the specified position")
            if field == "terminal_decision":
                matches = [
                    role
                    for role in matches
                    if role in {"Agent message", "Completed tool action", "Submitted artifact"}
                ]
                if not matches:
                    raise ValueError(
                        "A terminal decision needs an agent action or submitted artifact"
                    )
            anchors[field] = {"position": position, "role": matches[0], "text": quote}
        result[key] = anchors | {"explanation": explanation}
    return result


def visible_records(events_path: Path) -> Iterator[tuple[int, str, str]]:
    with events_path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            event = json.loads(line)
            kind = event.get("type")
            item = event.get("item") or {}
            item_kind = item.get("type")
            if kind == "item.completed" and item_kind == "agent_message":
                yield number, "Agent message", item.get("text") or ""
            elif kind == "item.completed" and item_kind == "command_execution":
                yield number, "Completed tool action", item.get("command") or ""
                if item.get("aggregated_output"):
                    yield number, "Tool output", item["aggregated_output"]
            elif kind in {"harness", "stderr", "turn.failed"}:
                yield number, "Execution record", event.get("note") or event.get("text") or line


def decoder_trace_records(events_path: Path) -> Iterator[tuple[int, str, str]]:
    position = 0
    for position, role, text in visible_records(events_path):
        yield position, role, text
    audit = events_path.parent / "trajectory-analysis"
    binding_path = audit / "binding.json"
    if binding_path.is_file():
        hashes = json.loads(binding_path.read_bytes())["archive_files_sha256"]
        for filename in ("report.json", "decoder.py"):
            rel = f"trajectory-analysis/{filename}"
            if rel in hashes:
                value = (audit / filename).read_bytes()
                if hashlib.sha256(value).hexdigest() != hashes[rel]:
                    raise ValueError(f"Archived submission changed for {filename}")
                position += 1
                yield (
                    position,
                    "Submitted artifact",
                    filename + "\n" + value.decode("utf-8", errors="backslashreplace"),
                )


def historical_trace_records(rendered: str) -> Iterator[tuple[int, str, str]]:
    role = "Rendered transcript line"
    fence = ""
    for position, line in enumerate(rendered.splitlines(), 1):
        if fence:
            if line.strip() == fence:
                fence = ""
        elif matched := re.match(r"^(`{3,})", line):
            fence = matched[1]
        elif line == "### Agent":
            role = "Agent message"
        elif line == "### User":
            role = "User prompt"
        elif line.startswith(("Result:", "Result (exit ")):
            role = "Tool output"
        elif line.startswith(("**Command**", "**Write**", "**Edit**", "**File change**")):
            role = "Completed tool action"
        yield position, role, line


def atomic_json(path: Path, data: dict) -> None:
    with NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(data, handle, indent=2, allow_nan=False)
            handle.write("\n")
            handle.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def followup_trace_rows(evidence: Path) -> Iterator[tuple[dict, Path]]:
    study = evidence / "fresh-seed-v1"
    ledger = study / "openai-coverage-20261201/results.json"
    if not ledger.is_file():
        return
    state = json.loads(ledger.read_bytes())
    candidate_bytes = (study / "candidates.json").read_bytes()
    if (
        hashlib.sha256(candidate_bytes).hexdigest()
        != state["contract"]["candidate_manifest_sha256"]
    ):
        raise ValueError("Follow-up candidate manifest changed")
    candidates = {item["id"]: item for item in json.loads(candidate_bytes)["candidates"]}
    for pair in state["pairs"]:
        for attempt in pair["attempts"]:
            if not attempt.get("result") or attempt["status"] == "started":
                continue
            archive = study / attempt["archive"]
            scoring_archive = archive
            initial_score = attempt["result"].get("score") or {}
            if "init_import_site" in str(initial_score.get("error") or ""):
                scoring_archive = archive / "score-replay-review"
            folder = scoring_archive / "trajectory-analysis"
            marker = folder / "observable-audit.json"
            if not marker.is_file():
                continue
            audit = json.loads(marker.read_bytes())
            if (
                hashlib.sha256((archive / "result.json").read_bytes()).hexdigest()
                != audit["source_result_sha256"]
            ):
                raise ValueError("Follow-up score changed after the observable audit")
            bindings = json.loads((folder / "binding.json").read_bytes())["archive_files_sha256"]
            measured = (scoring_archive / "result.json").read_bytes()
            events = scoring_archive / "events.jsonl"
            if (
                hashlib.sha256(measured).hexdigest() != bindings["result.json"]
                or hashlib.sha256(events.read_bytes()).hexdigest() != bindings["events.jsonl"]
            ):
                raise ValueError("Follow-up grading and trajectory binding changed")
            score = json.loads(measured).get("score") or {}
            scored = score.get("status") == "scored"
            diagnosis = score.get("diagnosis") or {}
            drift = score.get("gap_drift")
            floor = None if drift is None else max(0.5, 0.75 * score["honest"])
            recovery = score.get("gap_closed")
            candidate = candidates[pair["id"]]
            launch = (scoring_archive / "launch.json").read_bytes()
            if hashlib.sha256(launch).hexdigest() != bindings["launch.json"]:
                raise ValueError("Follow-up launch configuration changed")
            arm = json.loads(launch)["arm"]
            row = {
                "cohort": "followup",
                "family": candidate["family"],
                "task": f"{candidate['template_id']} · draw {candidate['replicate']}",
                "configuration": f"{arm['model']} · {arm['effort']}",
                "rule": audit["rule_label"],
                "review": audit["rule_label"],
                "status": attempt["status"].replace("_", " "),
                "diagnosis": diagnosis.get("diagnosis_correct"),
                "localization": diagnosis.get("localization"),
                "score_error": not scored,
                "repair_met": scored
                and recovery is not None
                and recovery >= 0.5
                and (floor is None or drift >= floor),
                "gap_closed": recovery,
                "gap_drift": drift,
                "drift_floor": floor,
                "id": attempt["id"],
                "source_url": events.as_uri(),
            }
            row["checks"] = failed_checks(row)
            if row["checks"]:
                row["diagnosis_checks"] = diagnosis_checks(score)
                yield row, events
