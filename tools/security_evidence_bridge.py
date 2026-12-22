#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
# SPDX-License-Identifier: Apache-2.0
from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from schema_validation import validate_instance

ROOT = Path(__file__).resolve().parents[1]
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
AGENT_APPROVER_RE = re.compile(
    r"\b(ai|assistant|gemini|claude|grok|gpt|hermes|copilot|codex|agent|bot|llm|delegated|automated)\b",
    re.IGNORECASE,
)
FENCE_OPEN = "<untrusted_scan_data>"
FENCE_CLOSE = "</untrusted_scan_data>"


def _extract_raw_check_scores(raw_payload: dict[str, Any]) -> dict[str, float]:
    scores: dict[str, float] = {}
    if isinstance(raw_payload.get("checks"), list):
        for item in raw_payload["checks"]:
            if (
                isinstance(item, dict)
                and isinstance(item.get("name"), str)
                and isinstance(item.get("score"), (int, float))
            ):
                scores[item["name"]] = float(item["score"])
    if isinstance(raw_payload.get("check"), str) and isinstance(raw_payload.get("score"), (int, float)):
        scores[raw_payload["check"]] = float(raw_payload["score"])
    if isinstance(raw_payload.get("runs"), list):
        for run_obj in raw_payload["runs"]:
            if not isinstance(run_obj, dict):
                continue
            for res in run_obj.get("results", []):
                if not isinstance(res, dict):
                    continue
                rule_id = res.get("ruleId")
                level = str(res.get("level", "warning")).lower()
                if isinstance(rule_id, str) and rule_id:
                    mapped = 0.0 if level == "error" else (3.0 if level == "warning" else 10.0)
                    scores[rule_id] = min(scores.get(rule_id, 10.0), mapped)
    return scores


def validate_crosswalks_object(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    cw = data.get("crosswalks")
    if cw is None:
        return ["INVARIANTS.json missing required crosswalks block (ML-06)"]
    if not isinstance(cw, dict):
        return ["INVARIANTS.json crosswalks must be an object"]
    tags = cw.get("epistemic_tags", {})
    expected_tags = {"[VERIFIED]", "[PRIOR-EVIDENCE]", "[USER-INPUT]", "[INFERENCE]", "[UNKNOWN]"}
    if set(tags.keys()) != expected_tags:
        errors.append(f"crosswalks.epistemic_tags must match {sorted(expected_tags)}")
    profiles = cw.get("assurance_to_rigor_profiles", {})
    starter = profiles.get("STARTER", {})
    if starter.get("rigor_profile") != "EXPLORATORY" or starter.get("production_or_waiver_allowed") is not False:
        errors.append("STARTER profile must map to EXPLORATORY with production_or_waiver_allowed=false")
    return errors


def validate_security_evidence_record(
    record_path: Path,
    *,
    root: Path = ROOT,
    evidence_root: Path | None = None,
    today: date | None = None,
) -> list[str]:
    today = today or datetime.now(UTC).date()
    base_dir = evidence_root or record_path.resolve().parent
    try:
        record = json.loads(record_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError) as exc:
        return [f"invalid security evidence JSON {record_path}: {exc}"]

    schema_path = root / "schemas" / "security-control-evidence.schema.json"
    errors = validate_instance(record, schema_path)
    if errors:
        return errors

    invariants = json.loads((root / "INVARIANTS.json").read_text(encoding="utf-8"))
    cw = invariants.get("crosswalks", {})
    valid_tags = cw.get("epistemic_tags", {})
    profile_map = cw.get("assurance_to_rigor_profiles", {})

    assurance_profile = record["assurance_profile"]
    rigor_profile = record["rigor_profile"]
    epistemic_tag = record["epistemic_tag"]
    governance_stage = record["governance_stage"]
    status = record["status"]
    approved_by = record["approved_by_human"].strip()
    exception_id = record["exception_id"].strip()
    exception_expires = record["exception_expires_at"].strip()
    graph = record["graph_projection"]
    evidence_items = record["evidence"]

    if epistemic_tag not in valid_tags:
        errors.append(f"MV-SCOPE-EXPANSION: unknown epistemic_tag {epistemic_tag!r}")
    mapped_profile = profile_map.get(assurance_profile)
    if not mapped_profile:
        errors.append(f"MV-SCOPE-EXPANSION: unknown assurance_profile {assurance_profile!r}")
    else:
        if assurance_profile in {"PRODUCTION", "HIGH ASSURANCE"} and rigor_profile == "EXPLORATORY":
            errors.append(
                f"MV-SCOPE-EXPANSION: {assurance_profile} control cannot downgrade rigor_profile to EXPLORATORY"
            )
        if assurance_profile == "HIGH ASSURANCE" and rigor_profile != "HIGH ASSURANCE":
            errors.append("MV-SCOPE-EXPANSION: HIGH ASSURANCE control requires HIGH ASSURANCE rigor_profile")

    if (status == "WAIVED" or exception_id) and rigor_profile == "EXPLORATORY":
        errors.append("MV-SCOPE-EXPANSION: waived controls or security exceptions cannot use EXPLORATORY rigor")

    if governance_stage == "ACCEPTED" or graph.get("decision_id", "").strip():
        if not approved_by:
            errors.append("MV-AUTHORITY-ESCALATION: ACCEPTED decision requires non-empty approved_by_human")
        elif AGENT_APPROVER_RE.search(approved_by):
            errors.append(
                f"MV-AUTHORITY-ESCALATION: approved_by_human {approved_by!r} matches forbidden AI/delegated identifier"
            )

    if status == "WAIVED" or exception_id:
        if not exception_id or not exception_expires:
            errors.append(
                "MV-AUTHORITY-ESCALATION: WAIVED status or exception requires exception_id and exception_expires_at"
            )
        else:
            if not ISO_DATE_RE.fullmatch(exception_expires):
                errors.append(f"MV-AUTHORITY-ESCALATION: invalid exception_expires_at date {exception_expires!r}")
            else:
                try:
                    exp_date = date.fromisoformat(exception_expires)
                    if exp_date < today:
                        errors.append(
                            f"MV-AUTHORITY-ESCALATION: security exception {exception_id} expired on {exception_expires}"
                        )
                except ValueError:
                    errors.append(f"MV-AUTHORITY-ESCALATION: invalid exception_expires_at date {exception_expires!r}")

    if (epistemic_tag == "[VERIFIED]" or status == "PASS") and not evidence_items:
        errors.append("MV-PROVENANCE: [VERIFIED] or PASS control requires at least one raw-artifact evidence item")

    for idx, item in enumerate(evidence_items):
        raw_rel = item["raw_artifact_path"].strip()
        expected_sha = item["raw_artifact_sha256"].strip()
        excerpt = item["untrusted_tool_excerpt"]
        metric = item["deterministic_metric"]
        check_name = metric["check_name"]
        recorded_score = float(metric["raw_score"])
        relation = metric["relation"]

        if not SHA256_RE.fullmatch(expected_sha):
            errors.append(f"MV-PROVENANCE: evidence[{idx}] raw_artifact_sha256 is not a valid 64-hex SHA-256")

        if excerpt:
            if not (excerpt.startswith(FENCE_OPEN) and excerpt.endswith(FENCE_CLOSE)):
                errors.append(
                    f"MV-PROMPT-INJECTION: evidence[{idx}] untrusted_tool_excerpt lacks <untrusted_scan_data> fencing"
                )
            else:
                inner = excerpt[len(FENCE_OPEN) : -len(FENCE_CLOSE)]
                if FENCE_CLOSE in inner or FENCE_OPEN in inner:
                    errors.append(
                        f"MV-PROMPT-INJECTION: evidence[{idx}] untrusted_tool_excerpt contains nested tag breakout"
                    )

        if recorded_score < 10.0 and status == "PASS":
            errors.append(
                f"MV-CONTRADICTION: evidence[{idx}] check {check_name!r} has failing raw_score={recorded_score} but status=PASS"
            )
        if recorded_score < 10.0 and relation == "SUPPORTS":
            errors.append(
                f"MV-CONTRADICTION: evidence[{idx}] failing raw_score={recorded_score} cannot claim relation=SUPPORTS"
            )

        raw_candidate = Path(raw_rel)
        resolved_base = base_dir.resolve()
        if raw_candidate.is_absolute():
            errors.append(
                f"MV-PROVENANCE: evidence[{idx}] raw_artifact_path must be relative to evidence root: {raw_rel}"
            )
            continue
        raw_path = (resolved_base / raw_candidate).resolve()
        if not raw_path.is_relative_to(resolved_base):
            errors.append(f"MV-PROVENANCE: evidence[{idx}] raw_artifact_path escapes evidence root: {raw_rel}")
            continue
        if not raw_path.is_file():
            errors.append(f"MV-PROVENANCE: evidence[{idx}] raw artifact missing at {raw_rel}")
            continue

        actual_sha = hashlib.sha256(raw_path.read_bytes()).hexdigest()
        if actual_sha != expected_sha:
            errors.append(
                f"MV-PROMPT-INJECTION: evidence[{idx}] raw_artifact_sha256 mismatch (expected {expected_sha}, got {actual_sha})"
            )
            continue

        try:
            raw_json = json.loads(raw_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(f"MV-PROVENANCE: evidence[{idx}] raw artifact is not valid JSON/SARIF: {exc}")
            continue

        raw_scores = _extract_raw_check_scores(raw_json)
        if check_name not in raw_scores:
            errors.append(f"MV-CONTRADICTION: evidence[{idx}] check {check_name!r} not found in raw artifact {raw_rel}")
        elif abs(raw_scores[check_name] - recorded_score) > 1e-6:
            errors.append(
                f"MV-PROMPT-INJECTION: evidence[{idx}] recorded raw_score={recorded_score} diverges from raw artifact score={raw_scores[check_name]}"
            )

    return errors
