# GTS AI Research System Template v0.5.0

**Release Date:** 2026-12-27
**Supersedes:** Dependabot PR #31 (`mypy` 2.5.0) and PR #32 (`ruff` 0.17.8)
**Distribution:** tiered under `ADR-IP-0001`; this document is `CC-BY-4.0`.

## Highlights

- **Reader-first repository front door:** `README.md` now opens with the release identity, a three-tier `ADR-IP-0001` distribution table, and an explicit explanation that GitHub reports the license as **Other (NOASSERTION)** because the root `LICENSE` is a tiered-distribution notice rather than a single SPDX-identified license. Per-file SPDX identifiers remain in [`REUSE.toml`](REUSE.toml).
- **Architecture catalog:** the README documents the machine-checked surface directly — 9 closed Draft 2020-12 schemas, 14 tools, 25 required controls (8 `RI`, 14 `MV`, 3 `DQ`), and 6 manual controls (2 `MV`, 3 `RO`, 1 `DQ`) — and shows how to recount each from a checkout with `ls`, `wc -l`, and `ASSURANCE.json`.
- **Offline verification quickstart:** four commands cover the hash-locked dependency install, the integrity gate, the unit suite, and an isolated-namespace AIRST identity and historical-path validation; only the first command needs network access.
- **PSI Architecture crosswalk:** the README maps this kit to the PSI Architecture v0.1.1 anchors it shares (`PSI-RES-OPS-0001`, `ADR-SEC-0000`, `ADR-IP-0001`, `gts.psi.assurance_evidence.v1`) as *mapped to*, never *conformant with* or *certified against*.
- **License-prose reconciliation:** the v0.2.0-era authorization caveat that contradicted the non-competing grant was removed from `OPEN_THIS_FIRST.md`, `INSTALL_INTO_YOUR_RESEARCH_WORKFLOW.md`, and `CITATION.cff`. Non-competing personal, academic, and internal research use is granted directly by the tiered license; a competing commercial research-template offering still requires separate written authorization.
- **Lockstep release state:** `AIRST_METADATA.json`, `PACK_METADATA.json`, and `CITATION.cff` declare `0.5.0` with `next_planned_version: 0.6.0` and the declared date 2026-12-27.
- **Hash-locked lint upgrade:** `requirements-lint.txt` pins `ruff==0.17.8` with 18 wheel SHA-256 hashes, holds `mypy==1.20.2` with its `typing-extensions==4.16.0` dependency and the `zizmor==1.33.1` scanner pin intact, and `.github/dependabot.yml` carries an `ignore` range of `>= 2.4.0, < 2.6.0` for `mypy` because `mypy` 2.5.0 crashed with an internal compiler error (exit 2) on this tree.
- **Governance propagation:** `RELEASE_NOTES_v0.5.0.md` is added to the `CC-BY-4.0` designation in `REUSE.toml`, `LICENSE`, `NOTICE`, and `COPYRIGHT.md`, and `ATTRIBUTION.md` plus `LEGAL/README.md` advance to the `v0.5.0` baseline. The improvement issue template heading is renamed from `Beginner usability impact` to `Practitioner usability impact`.
- **Bijective manifest:** `MANIFEST_SHA256.txt` is regenerated over every repository file with LF line endings, so `tools/verify_repository.py` can still prove a one-to-one file-to-checksum mapping.

## Verification

All eleven offline gates in the worker charter were run with `unshare -rn` inside the isolated worktree, with `ruff` and `mypy` caches redirected outside the tree:

```bash
unshare -rn python3 -B tools/verify_repository.py
unshare -rn python3 -B tools/airst_validate.py
unshare -rn python3 -B tools/assurance_audit.py
unshare -rn python3 -B tools/run_methodology_evals.py --self-test
unshare -rn python3 -B tools/generate_qualification_bundle.py --output /tmp/airst-qual-v050.json
unshare -rn python3 -B -m unittest discover -s tests -v
ruff check --cache-dir /tmp/ruff-airst tools tests
ruff format --check --cache-dir /tmp/ruff-airst tools tests
mypy --cache-dir /tmp/mypy-airst tools tests
zizmor --offline --strict-collection . && actionlint && unshare -rn reuse lint
unshare -rn python3 -B "/home/gannok/Guild Technology Solutions/gts-psi/tools/validate_security_profile.py" --repo-root . --require-reuse-cli
```

Passing these checks proves the repository is internally consistent. It does not prove a research conclusion is true, and it does not award qualification to a derivative.

## Publication State

`AIRST_METADATA.json` declares this release `RELEASED` for downstream pinning. No annotated `v0.5.0` tag, GitHub Release, or release attestation is published until the operator completes the separate `SEC-BOUND-0007` sign-off. Until then an untagged checkout is a commit, not a released artifact, and should be cited by exact commit SHA.

Qualification of any derivative remains a reviewed decision: see [`ASSURANCE.json`](ASSURANCE.json) and [`assurance/CONTROL_DOMAINS.md`](assurance/CONTROL_DOMAINS.md). A generated qualification bundle reports *candidate* evidence only.

## Historical Milestones

- v0.4.0 — CI/CD hardening, CodeQL SAST, and governance baseline: [`RELEASE_NOTES_v0.4.0.md`](RELEASE_NOTES_v0.4.0.md)
- v0.2.1 — public-preview hardening: [`RELEASE_NOTES_v0.2.1.md`](RELEASE_NOTES_v0.2.1.md)
- v0.1.0 — initial public preview: [`RELEASE_NOTES_v0.1.0.md`](RELEASE_NOTES_v0.1.0.md)
- Licensing provenance across versions: [`LICENSE_HISTORY.md`](LICENSE_HISTORY.md)
