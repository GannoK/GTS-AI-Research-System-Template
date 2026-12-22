# GTS AI Research System Template v0.4.0

**Release Date:** 2026-12-22  
**Supersedes:** Dependabot PR #27 (`github/codeql-action/upload-sarif` -> `v4.39.7`)

## Highlights

- **CI/CD & Supply-Chain Hardening:** Preserves the required `verify` status check while adding `verify-windows` (`.gitattributes` LF normalization), `lint-and-typecheck` (`ruff` + `mypy` with caches isolated to `RUNNER_TEMP`), `workflow-security` (hash-locked `zizmor --offline --strict-collection .` + `actionlint`), `reuse-compliance`, and `.github/workflows/codeql.yml` (`python` + `actions` matrix).
- **Scoped Release Provenance:** Moves release attestation write permissions to job scope in `.github/workflows/release-evidence.yml`, attests both the deterministic `.tar.gz` archive and `airst-qualification-bundle.json`, and stages offline `.sigstore.json` bundles when emitted.
- **Security & Static Quality:** Enforces `evidence_root` containment (`is_relative_to`) and UTC ISO-date checks in `tools/security_evidence_bridge.py`, forbids `permissions: write-all` in `tools/assurance_audit.py`, resolves `mypy`/`ruff` findings, and closes root object contracts across `schemas/*.schema.json`.
- **Governance Baseline:** Adds `NOTICE`, `security/security_profile.yaml` (`gts.security.boundaries/v1.1`, Profiles A + B), `security/SECURITY_BOUNDARIES.md` (`SEC-BOUND-0010` Blast Radius Matrix), and negative regression tests in `tests/test_ci_security_hardening.py`.

## Consumer Attestation Verification (`SEC-BOUND-0005`)

```bash
gh attestation verify gts-ai-research-system-template-v0.4.0.tar.gz \
  --repo GannoK/GTS-AI-Research-System-Template \
  --signer-workflow GannoK/GTS-AI-Research-System-Template/.github/workflows/release-evidence.yml \
  --deny-self-hosted-runners
```

For air-gapped environments, verify against the companion `.sigstore.json` bundle and pinned trusted root.

## Alert Dispositions

- **Fixed in branch:** Scorecard `SASTID` (CodeQL `python` + `actions` + `zizmor` + `actionlint`), `CWE-22` bridge path containment, PR #27 `v4.39.7` pin.
- **Accepted solo-maintainer adaptation (`SEC-BOUND-0007`):** `BranchProtectionID` and `CodeReviewID`.
- **Deferred:** `FuzzingID`, `CIIBestPracticesID`, and `CITestsID` trend updates.
