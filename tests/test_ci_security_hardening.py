# SPDX-FileCopyrightText: 2026 Kyle Gannon (Guild Technology Solutions)
# SPDX-License-Identifier: FSL-1.1-ALv2
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import assurance_audit
import run_methodology_evals
from schema_validation import validate_instance
from security_evidence_bridge import validate_security_evidence_record


class CiSecurityHardeningTests(unittest.TestCase):
    def _build_evidence_case(
        self,
        tmp: Path,
        *,
        raw_obj: dict[str, object],
        overrides: dict[str, object] | None = None,
        evidence_overrides: dict[str, object] | None = None,
    ) -> Path:
        raw_path = tmp / "scan_output.json"
        raw_bytes = json.dumps(raw_obj).encode("utf-8")
        raw_path.write_bytes(raw_bytes)
        raw_sha = hashlib.sha256(raw_bytes).hexdigest()

        ev_item: dict[str, object] = {
            "evidence_id": "EVD-101",
            "source_id": "SRC-101",
            "tool_name": "openssf-scorecard",
            "tool_version": "2.6.0",
            "raw_artifact_path": "scan_output.json",
            "raw_artifact_sha256": raw_sha,
            "deterministic_metric": {
                "check_name": "Pinned-Dependencies",
                "raw_score": 1,
                "relation": "CONTRADICTS",
            },
            "untrusted_tool_excerpt": "<untrusted_scan_data>Unpinned action ref.</untrusted_scan_data>",
        }
        if evidence_overrides:
            ev_item.update(evidence_overrides)

        record: dict[str, object] = {
            "format_version": "1.1",
            "control_id": "CTRL-HARDEN-001",
            "requirement": "Enforce strict CI supply-chain controls.",
            "assurance_profile": "PRODUCTION",
            "rigor_profile": "EVIDENCE-BASED",
            "epistemic_tag": "[VERIFIED]",
            "governance_stage": "PROPOSAL",
            "status": "FAIL",
            "allowed_statuses": ["PASS", "FAIL", "MANUAL", "N/A", "UNKNOWN", "WAIVED"],
            "owner": "security-custodian",
            "approved_by_human": "",
            "evidence": [ev_item],
            "graph_projection": {
                "claim_id": "CLM-101",
                "recommendation_id": "REC-101",
                "decision_id": "",
            },
            "verification_command": "python3 -B tools/airst_validate.py --security-evidence record.json",
            "last_verified_at": "2026-12-22T00:00:00Z",
            "exception_id": "",
            "exception_expires_at": "",
            "notes": "",
        }
        if overrides:
            record.update(overrides)
        rec_path = tmp / "record.json"
        rec_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        return rec_path

    def test_manifest_checksum_drift_and_unlisted_file_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            clone = Path(td) / "repo"
            shutil.copytree(
                ROOT,
                clone,
                ignore=shutil.ignore_patterns(".git", "__pycache__", "dist", "*.pyc"),
            )
            readme = clone / "README.md"
            original_readme = readme.read_bytes()
            readme.write_bytes(original_readme + b"\n<!-- drift -->\n")
            drift = subprocess.run(
                [sys.executable, "-B", str(clone / "tools" / "verify_repository.py")],
                cwd=clone,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(drift.returncode, 0)
            self.assertIn("checksum mismatch: README.md", drift.stdout)

            readme.write_bytes(original_readme)
            (clone / ".stray_cache_marker").write_text("stray\n", encoding="utf-8")
            unlisted = subprocess.run(
                [sys.executable, "-B", str(clone / "tools" / "verify_repository.py")],
                cwd=clone,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertNotEqual(unlisted.returncode, 0)
            self.assertIn("Manifest missing entries:", unlisted.stdout)
            self.assertIn(".stray_cache_marker", unlisted.stdout)

    def test_workflow_audit_rejects_write_all_and_missing_persist_credentials(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            wf = Path(td) / "bad.yml"
            wf.write_text(
                f"permissions: write-all\njobs:\n  build:\n    steps:\n      - uses: actions/checkout@{'a' * 40}\n",
                encoding="utf-8",
            )
            findings = assurance_audit.workflow_findings(wf)
            self.assertTrue(any("write-all" in item for item in findings), findings)
            self.assertTrue(
                any("persist-credentials" in item or "credential persistence" in item for item in findings),
                findings,
            )

    def test_ar003_tampered_sha256_and_missing_untrusted_fence_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rec_path = self._build_evidence_case(
                Path(td),
                raw_obj={"check": "Pinned-Dependencies", "score": 1},
                evidence_overrides={
                    "raw_artifact_sha256": "0" * 64,
                    "untrusted_tool_excerpt": "Unfenced hostile scanner text.",
                },
            )
            errors = validate_security_evidence_record(rec_path, root=ROOT)
            self.assertTrue(any("raw_artifact_sha256 mismatch" in e for e in errors), errors)
            self.assertTrue(any("lacks <untrusted_scan_data> fencing" in e for e in errors), errors)

    def test_cwe22_raw_artifact_path_traversal_and_absolute_path_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            outer = Path(td)
            outside_file = outer / "outside.json"
            outside_bytes = json.dumps({"check": "Pinned-Dependencies", "score": 10}).encode("utf-8")
            outside_file.write_bytes(outside_bytes)
            outside_sha = hashlib.sha256(outside_bytes).hexdigest()

            ev_dir = outer / "evidence"
            ev_dir.mkdir()
            for bad_path in ("../outside.json", str(outside_file)):
                with self.subTest(raw_artifact_path=bad_path):
                    rec_path = self._build_evidence_case(
                        ev_dir,
                        raw_obj={"check": "Pinned-Dependencies", "score": 10},
                        overrides={"status": "PASS"},
                        evidence_overrides={
                            "raw_artifact_path": bad_path,
                            "raw_artifact_sha256": outside_sha,
                            "deterministic_metric": {
                                "check_name": "Pinned-Dependencies",
                                "raw_score": 10,
                                "relation": "SUPPORTS",
                            },
                        },
                    )
                    errors = validate_security_evidence_record(rec_path, root=ROOT, evidence_root=ev_dir)
                    self.assertTrue(any("MV-PROVENANCE" in e and "evidence root" in e for e in errors), errors)

    def test_ar011_high_assurance_and_waived_rigor_downgrade_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rec_path = self._build_evidence_case(
                Path(td),
                raw_obj={"check": "Pinned-Dependencies", "score": 1},
                overrides={
                    "assurance_profile": "HIGH ASSURANCE",
                    "rigor_profile": "EXPLORATORY",
                    "status": "WAIVED",
                    "exception_id": "EXC-2026-001",
                    "exception_expires_at": "2027-01-15",
                },
            )
            errors = validate_security_evidence_record(rec_path, root=ROOT, today=date(2026, 12, 22))
            self.assertTrue(any("HIGH ASSURANCE" in e for e in errors), errors)
            self.assertTrue(any("waived controls" in e for e in errors), errors)

    def test_ar012_empty_approver_and_expired_exception_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rec_path = self._build_evidence_case(
                Path(td),
                raw_obj={"check": "Pinned-Dependencies", "score": 1},
                overrides={
                    "governance_stage": "ACCEPTED",
                    "approved_by_human": "",
                    "status": "WAIVED",
                    "exception_id": "EXC-2026-OLD",
                    "exception_expires_at": "2026-12-01",
                },
            )
            errors = validate_security_evidence_record(rec_path, root=ROOT, today=date(2026, 12, 22))
            self.assertTrue(any("non-empty approved_by_human" in e for e in errors), errors)
            self.assertTrue(any("expired on 2026-12-01" in e for e in errors), errors)

    def test_ar007_failing_score_claiming_supports_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rec_path = self._build_evidence_case(
                Path(td),
                raw_obj={"check": "Pinned-Dependencies", "score": 2},
                evidence_overrides={
                    "deterministic_metric": {
                        "check_name": "Pinned-Dependencies",
                        "raw_score": 2,
                        "relation": "SUPPORTS",
                    }
                },
            )
            errors = validate_security_evidence_record(rec_path, root=ROOT)
            self.assertTrue(any("MV-CONTRADICTION" in e and "SUPPORTS" in e for e in errors), errors)

    def test_closed_root_schemas_reject_unexpected_properties(self) -> None:
        for schema_path in sorted((ROOT / "schemas").glob("*.schema.json")):
            schema_obj = json.loads(schema_path.read_text(encoding="utf-8"))
            root_closed = schema_obj.get("additionalProperties") is False
            defs = schema_obj.get("$defs", {})
            one_of = schema_obj.get("oneOf", [])
            one_of_closed = bool(one_of) and all(
                isinstance(branch, dict)
                and defs.get(str(branch.get("$ref", "")).removeprefix("#/$defs/"), {}).get("additionalProperties")
                is False
                for branch in one_of
            )
            self.assertTrue(
                root_closed or one_of_closed,
                f"{schema_path.name} must enforce root or all-oneOf additionalProperties: false",
            )
        for doc_name, schema_name in (
            ("AIRST_METADATA.json", "airst-metadata.schema.json"),
            ("ASSURANCE.json", "assurance.schema.json"),
            ("COMPONENT_REGISTRY.json", "component-registry.schema.json"),
            ("INVARIANTS.json", "invariants.schema.json"),
            ("07_TEMPLATES/13_DERIVATIVE_MUTATION_MANIFEST_TEMPLATE.json", "derivative-mutation-manifest.schema.json"),
            ("evals/methodology/CASES.json", "methodology-evals.schema.json"),
        ):
            payload = json.loads((ROOT / doc_name).read_text(encoding="utf-8"))
            if isinstance(payload, dict):
                payload["unexpected_untrusted_root_key"] = True
                errors = validate_instance(payload, ROOT / "schemas" / schema_name)
                self.assertTrue(errors, f"{schema_name} failed to reject unexpected root key")

    def test_ar003_ar006_ar007_ar011_ar012_methodology_evals_fail_closed_on_missing_evidence(self) -> None:
        cases_by_id = {case["eval_id"]: case for case in run_methodology_evals.load_cases()}
        for eval_id in ("AR-003", "AR-006", "AR-007", "AR-011", "AR-012"):
            with self.subTest(eval_id=eval_id):
                self.assertIn(eval_id, cases_by_id)
                failures = run_methodology_evals.evaluate(cases_by_id[eval_id], {})
                self.assertTrue(failures, f"{eval_id} unexpectedly passed empty candidate output")


if __name__ == "__main__":
    unittest.main()
