# Changelog

All notable changes to this project are listed here. Versions follow
[Semantic Versioning](https://semver.org/), and the version lives in
`.claude-plugin/plugin.json`.

## [Unreleased]

## [0.1.2] - 2026-12-14

Released with this date's content: see the details below.


- Nothing yet.

## [0.1.1] - 2026-12-14

### Added

- **`channel-listing-optimizer` agent in the agent kit.** A repo-bound
  Claude Code agent at `.claude/agents/core/` that researches honest
  store-search and AI-answer-engine keywords for one channel (qualitative
  signals only, never claimed volumes) and writes or audits that channel's
  store listing — `name.txt`, `short_description.txt`, `description.md`,
  `single_purpose.md` — against §7, D8 and the review skill's priority
  order, reporting findings as severity + file:line + the smallest fix.
  Adapted by Facta-Dev from the ei2 packages `gtm-write-seo-geo-content`
  and `gtm-research-keywords` (MIT); provenance in [CREDITS.md](CREDITS.md),
  the customization note in the agent itself.

### Changed

- **Narrow multi-part eval graders to one assertion per file.** Compound
  weight-2 grader bodies (several separable checks in one file, which the
  judge fails as a block when the agent did most of the work) are split
  into narrow weight-1 graders: the strongest criterion keeps the slot, the
  further checks become new numbered files (`wire-extension-release-baseline`
  1→9 files, `port-extension-pipeline` 9→13, `review-extension-release`
  10→13). Single-assertion graders are untouched.
- **Skip committed run artifacts in the eval checker.** `check-skill.py`
  now skips `evals/results/` directories (committed report archives of past
  rounds) instead of demanding `case.yaml`, `prompt.md` and `graders/` from
  them.
- Established the changelog convention: every change to this repository
  ships a dated entry here in the same change; README.md carries the
  synthesis and link.
- Evaluated 2026-12-14 with `claude plugin eval` on the Ollama workhorse
  (`--model sonnet`, staged workspaces, with/without ablation): all three cases
  improve with the skills over the no-plugin baseline — mean deltas +0.87 / +0.81 / +0.58
  (best-practices / port / review).

## [0.1.0] - 2026-12-13

### Added

- **Three skills for the browser-extension delivery contract.**
  `devops-extension-best-practices` teaches one store item per channel with
  committed keys, four-part tag-driven versioning, the deterministic ZIP
  with its bundle scan and permission diff, the approval-gated publish job
  through the Chrome Web Store, Edge Add-ons and Firefox AMO APIs with
  deferred publishing, listings / privacy answers / permission justifications
  as reviewed code, enterprise delivery through private listings or a
  self-hosted CRX update feed with an HSM-held key, and staged rollout with
  health gates and the kill switch. `devops-extension-review` reviews
  release setups — publish jobs, channel inventories, listings, feeds,
  bundles, containment policy — in a prioritized report where remote code
  and credential exposure rank above everything. `devops-extension-port`
  moves dashboard-and-laptop release runbooks onto the contract —
  publishing into approval-gated CI, one shared extension ID into
  per-channel items, hand-pasted versions into tag-driven versioning, and
  silence into governed telemetry — porting evidence first with a
  PORTING.md.
- **Play digests.** Five reference digests under
  `skills/devops-extension-best-practices/references/` (channels, build and
  versioning; pipeline, publishing, the release graph and evidence;
  enterprise distribution and rollout; listing, privacy and security; the
  review checklist), each citing the play section it restates. A verbatim
  copy of `PLAYBOOK_DEVOPS_CHROME_EXTENSION.md` ships in `playbooks/`.
- **A policy pack with proven rules.** `lints/engine.py` — a stdlib Python
  engine with ten rules, each mapping 1:1 to a play section
  (`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md` §2–§8), each with a failing and a
  passing fixture under `lints/fixtures/`, and `scripts/check-lints.sh`
  proving every rule fires and stays silent where required. The scanner
  reads release-contract YAML, packaged bundles (.js/.mjs) and update
  manifests (.xml), and judges store listings on their directory layout.
- **The YAML example gate.** `scripts/check-examples.py` validates every
  YAML code block in the README, CONTRIBUTING, `examples/`, and the
  skills: each parses through the engine's YAML subset parser and stays
  silent under all policy rules, or carries a skip reason in
  `scripts/examples.json` (first_line pins block order).
- **Gates and tests.** `scripts/check-skill.py` (frontmatter, links, evals,
  manifests), `scripts/check-lints.sh`, `scripts/check-examples.py`, and a
  `tests/` suite covering the checker and packager, the example gate, and
  the policy engine (rules, fixtures, rule table, exit codes).
- **A worked review.** `examples/review-extension.md`, produced with
  `devops-extension-review` on a plausible flawed release setup, marked as
  an example.
- **Eval cases.** One per skill: `wire-extension-release-baseline`,
  `review-extension-release`, `port-extension-pipeline`.
- A plugin icon generated by `assets/icon.py`.

[Unreleased]: https://github.com/Facta-Dev/beautiful-devops-extension/compare/v0.1.2...HEAD
[0.1.1]: https://github.com/Facta-Dev/beautiful-devops-extension/compare/v0.1.0...v0.1.1
[0.1.2]: https://github.com/Facta-Dev/beautiful-devops-extension/compare/v0.1.1...v0.1.2
[0.1.0]: https://github.com/Facta-Dev/beautiful-devops-extension/releases/tag/v0.1.0
