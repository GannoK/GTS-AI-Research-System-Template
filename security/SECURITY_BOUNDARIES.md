# Security Boundaries — `gts-ai-research-system-template`

## 1. Profile & Governance Scope

- **Project ID:** `gts-ai-research-system-template` (`GTS-AIRST`)
- **Master Templates:** `ADR-SEC-0000` (`gts.security.boundaries/v1.1`), `ADR-IP-0001`
- **Software Class:** `research_pipeline_template`
- **Active Profiles:** `A_CORE_CONTAINMENT`, `B_EPHEMERAL_PROVENANCE`
- **Claim Discipline:** External frameworks (NIST SSDF, OWASP LLM/Agentic, ISO/IEC 42001) are documented strictly as architecturally aligned, while only mechanically executed checks (REUSE 3.3, JSON Schema Draft 2020-12, SLSA/Sigstore attestation verification) are reported as verified.

## 2. Supply-Chain & Consumer Attestation Verification (`SEC-BOUND-0005`)

Release archives (`dist/gts-ai-research-system-template-v*.tar.gz`) and qualification bundles (`dist/airst-qualification-bundle.json`) are attested on tag pushes by `.github/workflows/release-evidence.yml`. Downstream operators and agents must verify downloaded release artifacts before trusting prompts, schemas, or compiled packs:

```bash
gh attestation verify gts-ai-research-system-template-v0.4.0.tar.gz \
  --repo GannoK/GTS-AI-Research-System-Template \
  --signer-workflow GannoK/GTS-AI-Research-System-Template/.github/workflows/release-evidence.yml \
  --deny-self-hosted-runners
```

For air-gapped verification, pass the companion `.sigstore.json` bundle and cached trusted root (`--bundle release-archive.sigstore.json --custom-trusted-root trusted_root.json`).

## 3. Solo-Maintainer Scorecard Dispositions

- **Mechanically closed in CI:** `Pinned-Dependencies` (40-char commit SHAs + hash-locked `requirements-dev.txt` / `requirements-lint.txt`), `Token-Permissions` (workflow-level `contents: read`, job-scoped write grants), `SAST` (`codeql.yml` across `python` and `actions`), workflow SAST (`zizmor-action`), and `REUSE 3.3` (`reuse-action`).
- **Documented solo-maintainer adaptations (`SEC-BOUND-0007`):** `Branch-Protection` and `Code-Review` reflect single-custodian operation; branch protection rulesets remain enforced and are never weakened to chase score optics.

## 4. Blast Radius Matrix (SEC-BOUND-0010)

| Compromised Component | Worst-Case Impact | Mitigating Boundary |
| :--- | :--- | :--- |
| Prompt & Markdown Templates (`03_PROMPTS/`, `02_RESEARCH_KNOWLEDGE_TEMPLATE/`) | Downstream AI assistant receives weakened research rules or adversarial instructions. | Treated strictly as advisory text; `MANIFEST_SHA256.txt` bijection, `tools/airst_validate.py`, and tag-signed SLSA release attestations detect tampering before consumption. |
| Security Evidence Bridge (`tools/security_evidence_bridge.py`) | Hostile scan output launders failing controls into `PASS`/`ACCEPTED` or reads files outside evidence directory. | Deterministic raw-artifact SHA-256 verification, strict `evidence_root` path-containment (`is_relative_to`), `<untrusted_scan_data>` anti-breakout fencing, rigor-downgrade floor, and human-approver rejection of AI identifiers. |
| GitHub Actions CI/CD Workflows (`.github/workflows/*.yml`) | Compromised third-party action or over-privileged token tampers with repository or release artifacts. | Full 40-char commit-SHA pins audited by `tools/assurance_audit.py`, `zizmor-action` offline audit, CodeQL `actions` SAST, `persist-credentials: false`, hash-locked `pip install --require-hashes --no-deps`, and job-scoped least-privilege permissions. |
| Release Evidence Builder (`tools/build_release_evidence.py`) | Unreleased or dirty working tree emitted as a signed release archive. | Hard release-identity guard validates `RELEASED` state, `new_release_declared: true`, exact tag-to-HEAD match, and clean tracked tree before creating `dist/`. |
| External Reference Auditor (`tools/check_external_references.py`) | Slow or hostile remote endpoint hangs scheduled CI job. | Bounded 12-second HTTP timeout, isolated `contents: read` schedule-only job, and zero write permissions or secret exposure. |
