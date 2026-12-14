---
name: devops-extension-review
description: >-
  Review a browser-extension release setup — the channel inventory, the
  packaging and publish pipeline, the store listings and privacy answers,
  the permission register, the enterprise update feed, the rollout gates and
  containment — against the facta browser-extension delivery playbook, and
  write a prioritized report where every finding cites the rule it breaks
  and shows the fix. Use whenever the user asks to review, audit, or check
  an extension release pipeline, a store listing, a CRX update feed, or an
  extension version for store delivery, or asks whether their extension
  release process is production-ready, even if they don't say "review".
  Pairs with the devops-extension-best-practices skill, which covers
  building new release setups.
---

# Extension release review

Review an extension release setup against the same contract the
`devops-extension-best-practices` skill teaches, and report what to change.
The output is a review, not a rewrite: the reader decides what to fix. Only
rewrite pipeline files, listings or manifests when the user asks for that.

> Playbook set: start with
> [`PLAYBOOK_MASTER.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_MASTER.md)
> — then
> [`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
> (a verbatim copy lives in this repo at
> [`playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](../../playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)).
> This skill restates that contract as an ordered audit; `§N` cites the
> play's sections, and `CHROME_EXTENSION §N` cites the design play. When a
> Python toolchain is available, run `python3 lints/engine.py <files>` from
> the beautiful-devops-extension repo on the release documents under
> review; the rules there are the machine-checkable subset of the play.

## Deterministic pre-pass (Open Code Review)

Before walking the checklist, let `ocr` decide *what* to review and seed
the rule set:

1. `ocr delegate preview --format json` lists the reviewable files, the
   excluded files and the reason; review every reviewable file.
2. `ocr delegate rule --format json <path...>` returns the base rule group
   per language; treat it as the minimum bar under this skill's categories.
3. For a deeper pass, `ocr review --audience agent --format json --model
   <tier>` runs OCR's native pipeline over the same diff; fold its
   critical/high findings into the verdict.

Delegation is LLM-free. Native review reuses the Claude Code endpoint when
`ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN` are set, and takes the
model from `--model`. If `ocr` is not on `PATH`, note it and continue with
the audit. A critical/high finding from either mode is a BLOCK.

## 1. Decide the scope

- **What to read.** Review exactly what the user pointed at: a publish
  workflow or job, a channel inventory, a store listing tree, a permission
  register, a self-hosted update feed, a packaged bundle, a diff — or the
  whole release setup. For a diff, review the changed lines and anything
  they break.
- **Which layer.** Channels and IDs (§2), build and package (§3), pipeline
  gates (§4.1), the publish job (§4.2), enterprise feeds (§5), rollout and
  containment (§6), listing and privacy (§7), accounts and secrets (§8),
  observability and evidence (§9, §10). The threats differ: a publish-job
  review hunts unreviewed bytes and exposed credentials; a channel review
  hunts item reuse; a listing review hunts misdeclared data use.
- **Machine-checkable first.** Run the engine on the release documents
  under review; every finding the engine reports is a finding in the
  report, but the engine does not see everything — approvals, canary
  windows, drills and disclosure honesty need reading.

## 2. Priority order — what fails first

Rank findings by what can be lost:

1. **Policy-rejection exposure** — remote code in the package, obfuscation,
   undeclared data use, misleading install flows (§3, §7, §13): these are
   takedown and suspension classes, the whole store surface.
2. **Credential exposure** — store API credentials or the CRX signing key
   on laptops, runners, repos, or in the open (§8, §13): a stolen
   publisher account or signing key is the crown-jewel loss.
3. **Unreviewed or rebuilt bytes** — uploads from a developer's machine,
   a rebuild after tests, missing hash equality, non-deterministic
   packages (§3, §4.2, §13): the store ships what was never proven.
4. **Cross-channel contamination** — one ID, listing or credential shared
   across channels; endpoints not baked per channel (§2, §13).
5. **Permission increases without the procedure** — bundled with fixes, no
   register entry, no security review, no admin announcement (§6.4,
   Appendix B, §13): users get blocked prompts at the worst time.
6. **No containment** — no kill switch, no remote-config path, no rehearsed
   forward-fix (§6.3, D9, §13): hours or days to contain a bad build.
7. **Version monotonicity violations** — non-increasing versions, non-4-part
   schemes, source maps in the ZIP (§3, Appendix D, §13): the store
   rejects, or the traceability chain breaks.
8. **Rollout gate gaps** — no canary window, missing telemetry, promoted
   gates skipped (§6.1–§6.2, §13): public regressions.
9. **Disclosure gaps** — listing, privacy answers or justifications edited
   ad hoc or mismatched with behavior (§7, §13): misdeclaration and
   rejection.
10. **Observability and evidence gaps** — no version-distribution
    dashboard, no old-version-tail alerts, incomplete evidence bundle
    (§9, §10, §13): the bad build persists in the fleet.

Findings in tiers 1–3 are **must fix**: the release is not shippable with
them. A diff that breaks a rule the engine enforces is must-fix too.

## 3. What to check in the pipeline and publish job

- The ZIP built and tested in CI is the exact package uploaded to each
  store; hash equality is checked in the publish job before upload; no
  rebuild on the publisher's machine (§3, §4.2, preamble rule 4).
- Every submission publishes **deferred (or staged)**; go-live is
  triggered by the release, not by the store (§4.2, D7).
- Version monotonicity enforced in the job; four-part versions; BUILD from
  CI (§3, Appendix D — engine rule `extension-version-increases`).
- No source maps or dev files in the package; source maps go privately to
  the error tracker (§3, §14.2 — engine rule `bundle-no-source-maps`).
- Store API credentials as environment secrets in the protected
  environment, rotated, scoped to the publisher; second approval for
  stable publishes (§8, §4.2, Appendix A — engine rule
  `store-credentials-scoped`).
- Human approval gates: release owner (plus security when permissions
  changed); agents never approve or hold store roles (§4.2, §12, §11
  graph).
- Submission IDs recorded; review polls with timeouts; rejections stop the
  job and file an incident with the reviewer message (§4.2).

## 4. What to check in channels, package and feeds

- One store item per channel: distinct `key`/ID per channel, own listing,
  own permissions-register entry; no ID reuse (§2, §13 — engine rule
  `channel-item-separation`).
- Bundle scan clean: no `eval`, `new Function`, remote script URLs;
  remote data only, validated and signed (§3, preamble rule 7 — engine
  rule `bundle-no-remote-code`).
- Manifest and permission/host snapshot diffed; permission register
  entries with a justification per permission/host pattern (§3, §7,
  Appendix B — engine rule `permission-justifications`).
- Self-hosted feed (when present): HTTPS `codebase`, `hash_sha256` per
  served CRX, no downgrades, key in HSM (§5, Appendix C — engine rule
  `crx-update-feed-hardening`).

## 5. What to check in listings, privacy and containment

- Store listing in Git per store/locale: name, descriptions, screenshots;
  single-purpose statement; permission justifications; privacy practices
  matching the build (§7, D8 — engine rule `store-listing-code`).
- Privacy answers consistent with the manifest, telemetry config and
  network allowlist; support/privacy URLs live; no obfuscation (§7).
- Containment: managed policy keys include the kill switch, a signed
  remote-config path exists, forward-fix rehearsed, rollback = forward-fix
  documented (§6.3, D9, §14.1 — engine rule `kill-switch-declared`).
- Rollout: canary window with trusted testers or a pilot OU; staged
  percentages with gates; missing telemetry halts promotion (§6.1–§6.2).
- Permission-change procedure: announcements one release ahead, changes
  shipped alone, admin `ExtensionSettings` guidance (§6.4).
- Evidence bundle present for the last release(s): hashes, submission IDs,
  approvals, drill result (§10, §14.2).

## 6. Procedure

1. **Scan, then read.** Run `python3 lints/engine.py <files>` on the
   release documents, bundles and feeds; note every report as a finding.
   Then read the rest of the setup fully — approvals, canary practice,
   disclosure honesty — the engine only sees the file surface.
2. **Trace one submission.** Pick the last release and follow it: tag →
   build → artifact hash → approval → upload → store review → deferred
   go-live → staged rollout → 100% → evidence. Any missing link is a
   finding (§4.2, §11).
3. **Trace one credential.** Pick a store API credential and follow it:
   where it is stored, who can read it, when it was rotated, which job
   uses it. A laptop, repo or runner stop is a must-fix (§8).
4. **Trace one permission.** Pick the newest permission or host pattern
   and follow its trail: register entry, justification, security review,
   admin changelog. A gap is the §6.4 finding (Appendix B).
5. **Trace one containment.** Verify the kill switch exists as managed
   policy plus signed remote config, and find the drill evidence for this
   train. Nothing rehearsed is a must-fix (§6.3, D9).
6. **Write the report** (section 7). Cite `file:line`, the rule it breaks
   with the play section, and the smallest fix. Do not rewrite the files.
7. **End with what is already right.** Name the contract rules the setup
   already meets, so the reader calibrates the findings.

## 7. Report format

```markdown
# Review: <release setup, publish job, listing, or feed>

Must fix
1. <finding> — <file:line> breaks <rule (play §N)>:
   <the smallest fix>

Should fix
2. ...

Consider
3. ...

What the release setup already does well
- <contract rules it meets>
```

Every finding gets a location, a rule citation with the play section, and
a fix. Group repeated issues (ten submissions without recorded IDs are one
finding with a list of files). Mark store-behavior claims — review
timelines, rollout controls, API fields — with `(verify)` where the play
does.

[`examples/review-extension.md`](../../examples/review-extension.md) is
the **canonical report shape**: mirror its section order (Verdict, Must
fix, Should fix, Consider, What the release setup already does well) and
its finding anatomy (heading with `file:line` and the play sections,
quoted snippet, consequence, smallest fix).

## 8. Anti-pattern cheat sheet (§13)

Reject in review: uploading from a developer's machine or rebuilding after
tests; one ID/listing across channels; permission increases bundled with
bug fixes; personal publisher accounts, one owner, no hardware 2SV; API
credentials on laptops or in repos; remote code, obfuscation or undeclared
data use; the CRX key on CI runners; no kill switch or remote-config fix
path; skipping canary; ad-hoc listing and privacy edits; ignoring the
old-version tail; rolling back by unpublishing.

See [`examples/review-extension.md`](../../examples/review-extension.md)
for a full worked report on a plausible flawed release setup.
