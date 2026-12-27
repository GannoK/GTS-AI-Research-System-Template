# Changelog

## v0.5.0 — Repository Architecture and Public-Readiness Overhaul

- Restructured `README.md` around the reader's first decision: a three-tier `ADR-IP-0001` distribution table at the top, an explicit note that GitHub reports the license as `Other (NOASSERTION)` because the root `LICENSE` is a tiered notice rather than one SPDX license, a 9-schema / 14-tool / 25-control architecture catalog, a four-command offline verification quickstart, a PSI-Architecture v0.1.1 crosswalk, and a sponsorship link that grants no license exception and no qualification decision.
- Declared the lockstep release state as `0.5.0` with `next_planned_version: 0.6.0` across `AIRST_METADATA.json`, `PACK_METADATA.json`, and `CITATION.cff`. The declared date is 2026-12-27; no tag, GitHub Release, or attestation is published without operator sign-off.
- Removed the contradictory v0.2.0-era authorization caveat for permitted non-competing personal, academic, and internal research use from `INSTALL_INTO_YOUR_RESEARCH_WORKFLOW.md`, `OPEN_THIS_FIRST.md`, and `CITATION.cff`, while keeping the written-authorization requirement for competing commercial template offerings.
- Upgraded the hash-locked `ruff` pin to `0.17.8` in `requirements-lint.txt` with 18 wheel SHA-256 hashes, held `mypy==1.20.2`, and added a Dependabot ignore range of `>= 2.4.0, < 2.6.0` for `mypy`.
- Added `RELEASE_NOTES_v0.5.0.md` to `REUSE.toml` under `CC-BY-4.0` and to `NOTICE`, `LICENSE`, and `COPYRIGHT.md`, and advanced `ATTRIBUTION.md` and `LEGAL/README.md` to the `v0.5.0` baseline.
- Renamed the improvement issue-template heading from `Beginner usability impact` to `Practitioner usability impact`.
- Regenerated the LF-normalized `MANIFEST_SHA256.txt`. Changes were committed locally only: no push, merge, tag, or Dependabot PR closure.

## v0.4.0 — CI/CD Hardening, CodeQL SAST, Governance Baseline, and License Reconciliation

- Hardened GitHub Actions CI/CD with `verify-windows` (`.gitattributes` LF normalization), cache-isolated `lint-and-typecheck` (`ruff` + `mypy`), `workflow-security` (hash-locked `zizmor --offline --strict-collection .` + `actionlint`), `reuse-compliance`, and `.github/workflows/codeql.yml` (`python` + `actions` matrix).
- Scoped release attestation write permissions to job level in `.github/workflows/release-evidence.yml`, attested both the release archive and `airst-qualification-bundle.json`, added `pip` + 7-day cooldowns in `.github/dependabot.yml`, and superseded Dependabot PR #27 (`github/codeql-action/*` pinned to `v4.39.7`).
- Enforced strict `evidence_root` path containment (`CWE-22`) and UTC ISO-date checks in `tools/security_evidence_bridge.py`, blocked `permissions: write-all` in `tools/assurance_audit.py`, resolved `mypy`/`ruff` findings, closed root object contracts across `schemas/*.schema.json`, and added negative regression tests in `tests/test_ci_security_hardening.py`.
- Added `NOTICE`, `security/security_profile.yaml` (`gts.security.boundaries/v1.1`, Profiles A + B), `security/SECURITY_BOUNDARIES.md` (`SEC-BOUND-0010` Blast Radius Matrix), and `RELEASE_NOTES_v0.4.0.md`.
- Reconciled `LICENSE`, `NOTICE`, `PACK_METADATA.json`, `COPYRIGHT.md`, `ATTRIBUTION.md`, `CONTRIBUTING.md`, `LEGAL/README.md`, `THIRD_PARTY_NOTICES.md`, `DERIVATIVE_CONTRACT.md`, `INSTALL_INTO_YOUR_RESEARCH_WORKFLOW.md`, `OPEN_THIS_FIRST.md`, and `README.md` with `ADR-IP-0001` tiered licensing and REUSE 3.3 while preserving all `HISTORICAL_PATHS.json` locks.

## v0.3.0 — Hardened Parent Baseline and Dual-Tier Licensing

- Transitioned active licensing from the v0.2.x proprietary baseline to tiered REUSE 3.3 licensing (`Apache-2.0` Tier 1A schemas/validators; `FSL-1.1-ALv2` and `LicenseRef-GTS-Docs-NonCompeting` Tier 1B tooling and methodology materials).
- Added canonical identity and lineage metadata, invariant and component registries, security-control evidence bridge (`tools/security_evidence_bridge.py`, `schemas/security-control-evidence.schema.json`), and historical-file protection.
- Added parent/derivative contracts, mutation manifests, compatibility tooling, methodology evaluation fixtures, qualification-candidate bundles, and handoff helpers.
- Reconciled PR #9 with v0.2.1, preserving the beginner README, setup path, glossary, worked example, release notes, and historical licensing records. See the [repair and integration record](HARDENING/PR-9-RECONCILIATION-2026-10-11.md).

## v0.2.1 — Beginner Documentation and Onboarding

- Added plain-language explanations of LLMs, AI assistants, agents, prompts, tools, workflows, context, hallucinations, and RAG.
- Expanded the glossary while retaining the existing research definitions.
- Added a complete fictional research example showing how to use the existing source, evidence, claim, uncertainty, recommendation, decision, and handoff records.
- Clarified setup, the first-project workflow, and the distinction between the reference kit and a working research project.
- Clarified that historical v0.1.0 release archives do not contain the current version.
- Aligned the README, package metadata, and citation metadata with the GTS AI Research System Template name and repository.
- Updated the repository verifier's expected package version and regenerated the integrity manifest.
- Preserved the research workflow, template fields, rigor profiles, decision boundaries, and v0.2.0 proprietary licensing baseline.

## v0.2.0 — Proprietary Baseline

- Changed current distribution from the historical CC BY 4.0 public-preview model to a proprietary, all-rights-reserved model.
- Preserved the v0.1.0 CC BY 4.0 boundary at `legacy/v0.1.0-cc-by-4.0`.
- Added explicit copyright and license-history records.
- Added third-party rights tracking.
- Added contributor IP, chain-of-title, commercial-license, royalty/revenue-share, and AI-assisted-authorship governance templates.
- Updated contribution and pull-request controls to require rights/provenance disclosure.
- Updated package metadata and repository verification rules for the proprietary baseline.
- Preserved the research methodology and ADOPT → PROFILE → EXTEND → BUILD workflow unchanged.

### Legal note

Historical CC BY 4.0 grants for copies validly distributed under that license are not retroactively revoked. The v0.2.0 proprietary terms govern current distributions unless a file or separate written agreement expressly states otherwise.

### Counsel review

The legal templates are project governance and drafting aids, not a substitute for qualified legal advice. Complete jurisdiction, consideration, economic terms, and signature requirements with qualified counsel before execution.

## v0.1.0 — Public Preview

- First public downloadable release.
- Established EXPLORATORY, EVIDENCE-BASED, and HIGH ASSURANCE research profiles.
- Established ADOPT → PROFILE → EXTEND → BUILD method selection.
- Added source register, evidence ledger, claims ledger, conflict/uncertainty tracking, candidate interpretations, recommendations, and accepted-decision separation.
- Added contradiction and falsification workflows.
- Added provenance, source-verification, citation-chain, AI/RAG, prompt-injection, and hallucinated-citation guidance.
- Added reusable prompts, templates, checklists, and workflow guidance.
- Added drop-in workflow installation instructions.
- Normalized repository license to the canonical CC BY 4.0 legal text.

### Public-preview limitation

This release establishes the general framework. Formal domain-specific standards and reporting-guideline reconciliation remains planned before 1.0. High-assurance users should adopt the authoritative standards and qualified review appropriate to their domain.
