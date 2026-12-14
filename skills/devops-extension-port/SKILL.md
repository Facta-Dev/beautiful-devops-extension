---
name: devops-extension-port
description: >-
  Port an existing browser-extension release pipeline onto the facta
  browser-extension delivery contract: dashboard-plus-laptop publishing into
  an approval-gated CI publish job with deferred publishing, one shared
  extension ID into per-channel items with distinct keys, hand-pasted
  versions into four-part tag-driven versioning, ad-hoc listing edits into
  listing/privacy/justification files in Git, no containment into the
  kill switch plus remote-config path, and silent releases into governed
  telemetry with staged rollout — porting evidence and drills first, then
  writing a PORTING.md. Use whenever the user asks to adopt the release
  contract, separate channels, move publishing into CI, or migrate an
  enterprise CRX feed, even if they don't say "port". Pairs with the
  devops-extension-best-practices skill.
---

# Extension release port

The goal is the release setup the play would have produced for the same
extension: channels separated, versions machine-driven, publishing
approval-gated in CI, listings and justifications in Git, containment
rehearsed — with the same user-visible release cadence during the
migration, and the evidence trail ported first. The deliverable is a
working pipeline plus a `PORTING.md`, not a half-migrated one.

> Playbook set: start with
> [`PLAYBOOK_MASTER.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_MASTER.md)
> — then
> [`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
> (a verbatim copy lives in this repo at
> [`playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](../../playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)).
> `§N` cites the play's sections. Porting discipline (port behavior before
> convenience, tests first, record what changed) follows the same practice
> the other Beautiful port skills use.

## 1. Before the port

- **Inventory what exists.** List every release surface and how it is run
  today: which channel items exist (and which channels share one ID), how
  versions are decided and who pastes them, where the publish action runs
  (dashboard clicks, laptop scripts, CI), where store credentials live
  (shared notes, personal accounts, CI secrets), how listings and privacy
  answers are edited, whether telemetry exists, and how a bad build has
  ever been contained. §2 and §4.2 are the end state; the inventory
  decides the port order.
- **Order by risk.** Credentials and publisher-account hygiene come first
  (§8: accounts are crown jewels; a shared note with API credentials is a
  top finding), then channel separation (§2), then the publish pipeline
  (§4.2), then listings and justifications (§7), then rollout and
  containment (§6). Never change user-visible release behavior in the same
  step as changing how publishing runs.
- **Snap a baseline.** Before touching anything: current live versions per
  item, the artifact hashes that matched them, the last review messages
  from the stores, the current listing text and privacy answers, the
  permission set in each live item. The live item's permission set is the
  baseline for the first permission diff (Appendix B) — the diff gate on
  the ported pipeline compares against what the store actually serves.

## 2. Port the channels (§2)

- **One item per channel.** If today the same extension ID serves canary
  and stable, split: per-channel manifests with distinct `key` values
  committed per channel (§8) so IDs are stable, per-channel names and API
  endpoints, per-channel telemetry tags. Existing users keep the stable
  item as the stable channel; the new canary item starts from its own
  trusted-testers group (D3, D4).
- **Never reuse an ID**, even for a channel nobody uses: the ID is the
  store's pointer to permissions, reviews and fleet state.
- Register every item in the permissions register with its current
  permission set (§7).

## 3. Port the build and versioning (§3)

- **Deterministic packaging first**: sorted entries, fixed timestamps, no
  source maps, no dev files; the bundle scan (no `eval`, no `new
  Function`, no remote script URLs) and the CSP check land before the
  first CI upload, so the packager proves itself on the *old* release
  cadence before publishing through it.
- **Versions from the tag, not the keyboard**: adopt `ext/vMAJOR.MINOR.PATCH`
  tags with BUILD from the CI counter (Appendix D). Port the current live
  version in as the baseline: `previous_version` starts at what the store
  serves, and the next upload is strictly higher. Backfill the version
  history you can prove from store records; state plainly what cannot be
  proven.
- **Reproducibility**: verify that rebuilding the last released tree
  reproduces the store artifact hash, or record why it cannot (and what
  changed in the build to fix it going forward). A rebuild-verification
  that cannot run is not evidence — say so in PORTING.md with an owner and
  a date.

## 4. Port the publish pipeline (§4.2)

- **Adopt the pipeline before the tools.** Hash equality, version
  monotonicity, submission-ID recording, review polling with timeouts, and
  the rejection→incident path land in the first CI publish job, even if it
  only publishes the canary item (§14.1: the DoD rows are the port's
  acceptance tests).
- **Deferred publishing everywhere**: every upload — canary and stable —
  publishes deferred, so go-live stays with the release (D7). The port to
  deferred publishing is exactly the step that makes store review time
  survivable.
- **Credentials move to environment secrets** in the protected
  `extension-publish` environment: out of shared notes, personal accounts
  and laptops (§8). Rotate every credential the port reads or moves; a
  port assumes a leak. The release-manager role and hardware-backed 2SV
  are account work — schedule it with the owner count and recovery
  contacts (§8, §14.3).
- **Approvals**: release owner (+ security when permissions changed) as
  required reviewers; agents prepare, humans approve (§12, §11 graph).

## 5. Port listings, privacy and justifications (§7)

- **Scrape the store to Git, then review**: the current listing text,
  privacy answers and justifications become `store/<store>/<locale>/`
  files, reviewed as the baseline; from then on the dashboard only takes
  Git-reviewed text (D8). Screenshots flow into the locale/theme pipeline.
- **Consistency checks in CI**: the single-purpose statement, the privacy
  answers and the justifications are checked against the actual manifest
  and telemetry configuration — the check that catches drift between the
  declared and the built (§7).
- **Permission register**: backfill with every current permission/host
  pattern and its justification; the engine rule
  `permission-justifications` proves coverage. Patterns with no honest
  justification are candidates for removal, not for prose.

## 6. Port containment, rollout and telemetry (§6, §9)

- **Containment before rollout**: the managed policy `KillSwitch` plus the
  signed, schema-validated remote-config path land — and are drilled on
  the current item — before the first staged rollout runs on the new
  pipeline (§6.3, D9, §14.2). A containment path the port never fired is
  a plan, not a control.
- **Telemetry fields first**: `channel`, `version`, policy hash and the
  health-gate signals (errors, SW restarts, adapter match, uninstall
  rate) land with the first CI release, because **missing telemetry halts
  promotion** (§6.2, §9) — a rollout without gates cannot be gated.
- **Staged rollout**: canary with the trusted-testers/pilot group first
  (≥ 1–2 days), then 5% → 25% → 50% → 100% with gates and bake times
  (§6.1). The percentages are starting points to calibrate; store controls
  are `(verify)` items.
- **Enterprise feeds last**: migrating an enterprise path from a private
  listing to a self-hosted CRX feed (or the reverse) is its own staged
  move with its own admin communication — `ExtensionSettings` guidance to
  admins a release ahead, no downgrade below what fleets run (§5, §6.4).

## 7. Tests port first, then behavior

- Port the packaged-app E2E (real Chrome, fixture sites, policy tests
  with managed storage, upgrade N-1 → N, SW termination mid-flow,
  hostile-page tests), the permission diff gate and the store-policy lint
  before the first CI publish. Each is the test that proves the port
  works (§4.1).
- Run this repo's engine on the ported release documents and, where
  available, the store linting tools; the engine output — rules fired on
  the old setup, zero on the ported one — is the PR artifact; a reviewed
  engine run is itself evidence.
- The parity gate compares ported release behavior against **real store
  records** — the live version list, actual review timelines, submission
  IDs — never against a hand-written simulation of it. A number someone
  typed to stand in for the old process proves nothing.
- Evidence that cannot be produced yet — the first kill-switch drill, the
  first canary window — stays an **unmarked checklist row** in PORTING.md
  with the reason, the owner and a date, instead of a claim that will not
  survive a review.

## 8. PORTING.md

Every port ships one:

```markdown
# Porting <extension> releases to the contract

## Source state
- inventory of channels, items, IDs and which share one ID today
- live versions per item and the artifact hashes that (can be proven to)
  match, last store review messages
- where publishing runs today (dashboard/laptop/CI) and where credentials
  live (redacted), how listings are edited, what containment exists

## What changed
- channel separation decisions, keys, endpoints, telemetry tags
- versioning: tag scheme, BUILD source, baseline backfill and its proof
- publish pipeline: hash equality, monotonicity, submissions, deferred
  publishing, approvals, environment
- credential moves and rotations
- listing/privacy/justification files and the consistency checks

## What did not change
- user-visible release cadence and behavior (verified how)
- stable item ID and permission set (verified against the store)

## Verification
- engine run: N rules fired on the old setup, 0 on the ported documents
- packaged e2e (real Chrome, fixture sites, managed storage, upgrade
  N-1 → N, hostile pages) green on the ported pipeline's first build
- rebuild verification of the last release: reproducible or explained
- parity gate: compared against real store records (captured, not
  simulated)
- containment drill scheduled or run, with the evidence path

## Known gaps
- anything not yet under the contract, with an owner and a deadline
```

## 9. Rules of engagement

- Port behavior first, convenience never: the same user-visible release
  cadence and the same live item IDs after the port.
- No parallel permanent paths: the dashboard-only publish path is removed
  in the same release that the CI job proves itself; anything still
  publishable from a laptop is flagged for closure with a date (§4.2).
- Agents may read, draft and open PRs (§12); they never approve
  submissions, never hold store roles, and never hold the credentials of
  either the old path or the new one.
- The old credential locations are revoked in the same release the new
  ones are live; a moved-but-still-valid secret is a finding, not a
  step.
