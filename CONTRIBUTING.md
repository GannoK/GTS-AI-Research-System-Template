# Contributing

This repository uses tiered licensing under `ADR-IP-0001` and `REUSE.toml` (`Apache-2.0` for Tier 1A schemas/validators; `FSL-1.1-ALv2` and `LicenseRef-GTS-Docs-NonCompeting` for Tier 1B tooling and methodology guides; `CC-BY-4.0` for designated open specification/release-note documents). See `LICENSE` and `NOTICE`.

Substantive contributions intended for incorporation into project-owned intellectual property are not accepted solely because a pull request, issue, patch, document, or other submission is made.

Before substantive contribution:
- the contributor must have authority to provide the material;
- third-party and background IP must be disclosed;
- generative-AI use must be disclosed as required by `LEGAL/AI_ASSISTED_AUTHORSHIP_POLICY.md`;
- the applicable contributor, employment, contractor, or IP-assignment agreement must be executed;
- any compensation, royalty, revenue share, equity, credit, or other consideration must be documented separately where applicable.

For methodological and technical changes:
- distinguish fact from interpretation and recommendation;
- cite authoritative sources for substantive methodological claims;
- preserve contradictory evidence;
- avoid silently changing rigor profiles or authority boundaries;
- ensure every new or modified file is covered by `REUSE.toml` (`reuse lint`);
- regenerate `MANIFEST_SHA256.txt` with LF line endings;
- run `python -B tools/verify_repository.py`, `python -B tools/assurance_audit.py`, and `python -B -m unittest discover -s tests -v`.

Do not add a bespoke method merely because it is novel. Prefer ADOPT → PROFILE → EXTEND → BUILD.

See `LEGAL/CONTRIBUTOR_POLICY.md` and `LEGAL/CONTRIBUTOR_IP_ASSIGNMENT_TEMPLATE.md`.
