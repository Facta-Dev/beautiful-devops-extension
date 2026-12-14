---
name: devops-extension-best-practices
description: >-
  Build and run the release pipeline for a browser extension: per-channel
  builds and extension IDs, four-part versioning, the deterministic ZIP with
  its bundle scan, the CI publish job through the Chrome Web Store, Edge
  Add-ons and Firefox AMO APIs with deferred publishing, store-listing and
  privacy answers as code, admin-facing enterprise channels (private listings
  or a self-hosted CRX feed), staged rollout with health gates, and the kill
  switch plus permission-change procedure. Use this skill whenever you add or
  change a channel manifest, a publish workflow, a store listing, an update
  feed, rollout gates, or a permission register, or when someone asks whether
  an extension release setup is production-ready. Synthesized from the facta
  browser-extension delivery playbook.
---

# Extension release and store-delivery best practices

> Playbook set: start with
> [`PLAYBOOK_MASTER.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_MASTER.md) —
> the catalog, precedence and cross-playbook invariants — then
> [`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md),
> which this skill restates. A verbatim copy of the play ships in this
> repository at [`playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](../../playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md).
> The extension's design rules live in
> [`PLAYBOOK_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_CHROME_EXTENSION.md)
> and the platform delivery base in
> [`PLAYBOOK_DEVOPS_INFRA.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_INFRA.md);
> the security and testing contracts are
> [`PLAYBOOK_SECURITY.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_SECURITY.md)
> and [`PLAYBOOK_TESTS.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_TESTS.md).
> `§N` cites the play's sections. Dated claims the play marks carry that
> mark, and everything `(verify)`-marked is store behavior: API versions,
> field names, rollout controls and review timelines are re-verified at
> adoption, not memorized.

This skill teaches the contract an extension release setup must satisfy
before any user gets the bytes. Deeper digests live in `references/`:

- [`channels-build-and-versioning.md`](references/channels-build-and-versioning.md) —
  the ADR layer (§1), channels and IDs (§2), build, versioning, packaging
  (§3), the version scheme (Appendix D).
- [`pipeline-publishing-and-evidence.md`](references/pipeline-publishing-and-evidence.md) —
  gates (§4.1), the publish job (§4.2), the release graph (§11), evidence
  (§10), the workflow skeleton and permission-diff gate (Appendices A–B).
- [`enterprise-and-rollout.md`](references/enterprise-and-rollout.md) —
  enterprise channels (§5), rollout and containment (§6), runbooks
  (Appendices C, E–F).
- [`listing-privacy-and-security.md`](references/listing-privacy-and-security.md) —
  listing as code (§7), publisher accounts and secrets (§8), observability
  (§9).
- [`review-checklist.md`](references/review-checklist.md) — the DoD and
  quarterly checklists, anti-patterns, and the machine-checkable subset.

## 1. The nine rules that carry the release (preamble)

1. **Stores can't roll back** (preamble rule 1): a revert ships as a higher
   version, and immediate containment is the kill switch — managed policy
   plus signed remote config. Unpublishing breaks users; it is not recovery.
2. **Permissions are the release risk** (preamble rule 2, §6.4): permission
   or host-access increases are reviewed separately, batched, announced to
   admins at least a release ahead, and never bundled with urgent fixes.
3. **Channels are separate extensions** (§2, preamble rule 3): dev, staging,
   canary and stable have distinct extension IDs (`key`), names and API
   endpoints; they never share credentials or data.
4. **The same reviewed bytes go everywhere** (§3, §4, preamble rule 4): the
   ZIP built and tested in CI is the exact package uploaded to each store;
   no rebuilds on the publisher's machine.
5. **Store accounts are crown jewels** (§8, preamble rule 5): group
   publishers, hardware-backed 2-step verification, minimum roles, API
   credentials only in protected CI environments.
6. **Listings, privacy answers and permission justifications are code**
   (§7, preamble rule 6): diffed and reviewed like the permission register.
7. **No remote code, ever** (§3, preamble rule 7): remote *data* only,
   validated and signed.
8. **Observe the fleet** (§9, preamble rule 8): version distribution, errors,
   service-worker restarts, adapter match rates, enterprise policy states,
   store ratings.
9. **Humans submit and approve; agents prepare** (§4.2, §12, preamble
   rule 9): agents draft diffs, justifications and checklists via PRs;
   submission and publishing credentials stay in the protected job.

## 2. Decisions up front (§1)

Record each as an ADR before the first publish. The play's defaults: Chrome
Web Store primary (D1) with Edge Add-ons as the second Chromium target and
AMO only if a Firefox build is supported (D2); a **private CWS listing** as
the enterprise default and a **self-hosted CRX + update manifest** where
policy forbids store-hosted updates (D3); four channels — `dev`, `staging`,
`canary`, `stable` — as separate items keyed by distinct `key` values (D4);
a 4-part `MAJOR.MINOR.PATCH.BUILD` versioning scheme with `version_name`
human-readable (D5); CI publishing through the store APIs from a protected
environment after human approval (D6); trusted testers → staged percentage →
100% with health gates (D7); listing as code (D8); a kill switch of managed
policy plus signed remote config (D9); store-managed signing for listed
stores, CRX3 with an HSM-held key only for self-hosted feeds (D10); opt-in,
policy-governed telemetry (D11).

## 3. Channels, IDs and environments (§2)

- One store item per channel: own listing, own ID, own permissions-register
  entry. Never reuse an ID across channels; the `key` field (committed per
  channel) keeps dev/staging/canary IDs stable, and the published stable
  item's ID is store-controlled (§8).
- Endpoints are baked per channel and validated against policy allowlists;
  canary and stable talk to production, with canary scoped to pilot tenants
  or flags.
- Telemetry carries `channel` and `version` (§9): every fleet metric is
  attributable to the item that emitted it.

## 4. Build, versioning and packaging (§3)

- **Build**: Node/pnpm pinned with a frozen lockfile and `--ignore-scripts`;
  per-channel targets; a **manifest and permission/host snapshot generated
  and diffed** each build; `minimum_chrome_version` set to the oldest
  supported release, including Enterprise Extended Stable.
- **Version scheme (Appendix D)**: `MAJOR.MINOR.PATCH.BUILD`, each part
  ≤ 65535; the tag `ext/v1.9.2` drives the base, BUILD increments in CI;
  `version_name` stays human readable (`1.9.2 (canary)`). Every upload must
  be **strictly higher** than any previously uploaded — including rejected
  submissions.
- **Package**: deterministic ZIP (sorted entries, fixed timestamps), **no
  source maps**, no dev files, only required assets and locales; bundle scan
  for `eval`/`new Function`/remote script URLs (§ preamble rule 7); CSP
  check; size budget.
- **Attachments** (`DEVOPS_INFRA` §5.2): SHA-256, SBOM, provenance
  attestation, scan results; source maps uploaded **privately to the error
  tracker** with the release name — never in the ZIP.
- **Firefox** (if supported): a separate target from the same source,
  `web-ext lint`, and AMO's source-code submission (unminified source +
  reproducible build instructions) archived with the release.
- **Reproducibility**: the publish job verifies the uploaded ZIP hash equals
  the CI artifact hash before upload (§4.2); rebuild verification on a
  schedule.

## 5. Pipeline gates (§4.1)

All blocking: typecheck, lint and architecture rules; unit, ViewModel,
contract (message protocol) and integration tests including storage
migrations from every released fixture; **E2E in real Chrome against the
packaged ZIP** (popup, side panel, options, content scripts on fixture
sites, policy tests with managed storage, upgrade N-1 → N, service-worker
termination mid-flow, hostile-page tests); the **permission diff gate**
(§4.1, Appendix B: any new/changed permissions, host permissions,
`optional_*`, match patterns, `externally_connectable`,
`web_accessible_resources` fails CI unless the permission register,
justification text and security review are updated); CSP/remote-code scan,
dependency/SCA, secrets scan, SAST; accessibility, i18n completeness, size
and performance budgets; and the **store-policy lint** (single-purpose
statement present, privacy answers match behavior, no obfuscation, listing
assets present).

## 6. The publish job (§4.2)

The chain is: build/test (once) → artifact hash → sign/attest/SBOM →
**human approval** (release owner; security if permissions changed) →
upload ZIP to the canary item with **deferred** publish → wait for store
approval → install from the store in a clean profile and run E2E on the
store-delivered build → upload the same ZIP (stable item / Edge / AMO) →
after approval start the staged rollout → gates → 100% → seal evidence.

- Authenticate with the store APIs from **environment secrets** in the
  protected `extension-publish` environment; never on laptops or in repos
  (§8). The job checks the current live version and **refuses a
  non-increasing version**, records submission IDs, polls with timeouts, and
  stops with an incident on rejection, keeping the reviewer message.
- **Deferred publishing** keeps approved versions unpublished until you
  trigger go-live, aligning release timing with backend readiness (§4.2,
  D7).
- Listing edits the API does not cover go through the dashboard from
  Git-reviewed text with a checklist — never ad hoc (§4.2, §13).

## 7. Enterprise distribution (§5)

| Channel | How | Notes |
|---|---|---|
| Private CWS listing | Admin force-installs by ID via `ExtensionInstallForcelist`/`ExtensionSettings` with the CWS update URL | Store-managed updates; review and staged rollout still apply |
| Public listing + admin policy | Force-install/pin; `runtime_blocked_hosts`, `blocked_permissions` | Admins control hosts and permissions at runtime |
| Self-hosted CRX + update manifest | `update_url` in policy; CRX3 signed with **our key** (HSM); HTTPS hosting; per-OU/manifest cohort staging | Only when store-hosted updates are disallowed; we own update safety |
| Chrome Enterprise Core / Admin console | Fleet management, OU rollout, reports | Mirrors canary → fleet |

The self-hosted feed (Appendix C) serves a `gupdate` manifest with
`hash_sha256`, **never serves a lower version** than the latest approved,
runs over HTTPS from a hardened CDN, and keeps the signing key in
KMS/HSM with a rotation plan — the kill switch is unaffected by update
availability. Distribute `ExtensionSettings` and managed-storage JSON/ADMX
examples in the admin guide.

## 8. Rollout, health gates, containment (§6)

- **Stages (§6.1)**: canary with trusted testers or a pilot OU for at
  least 1–2 days and N active users → staged 5% → 25% → 50% → 100% (store
  percentage or OU-by-OU policy) with gates and bake times at each step.
- **Health gates (§6.2)**: per-version error rate, **service-worker
  crash/restart counts**, message-protocol validation failures, API error
  rates by version, **adapter match failure rate** per target site,
  content-script exceptions, `upgrade-required` rates, policy-application
  failures, uninstall rate and rating keywords, enterprise tickets. Missing
  telemetry halts promotion — an automatic alert, with a human halt.
- **Containment toolbox (§6.3)**: the kill switch (managed policy +
  signed remote config) disables page interaction within minutes; remote
  config (data only) fixes adapter breakage; backend gates reject
  incompatible versions with `upgrade-required`; the forward-fix release
  is the rollback; a paused staged rollout or a self-hosted known-good pin
  contains without store action. Never "roll back" by unpublishing.
- **Permission changes (§6.4)**: announce to admins at least one release
  ahead (changelog + admin guide), ship them alone, canary first, provide
  `ExtensionSettings` guidance so admins can pre-approve, watch
  disable/uninstall spikes, and record approvals in the register.

## 9. Listing, privacy and compliance as code (§7)

The `store/` tree carries listing text, privacy answers, permission
justifications and screenshots per store and locale, reviewed with
CODEOWNERS and **checked against actual behavior in CI** (manifest,
telemetry config, network allowlist): the single-purpose statement, one
justification per permission/host pattern reusing the permissions register,
and privacy-practices answers including certifications such as limited use.
Policy checklist per release: no remote code, no obfuscation, accurate
description, working support/privacy URLs, accessible UI, no misleading
install flows, data-use disclosure matches the build. Localization is a
pipeline, screenshots per locale/theme are generated, and store review
timelines are planned into the train — high-risk changes go to canary first.

## 10. Security and secrets (§8)

Group publisher accounts, organization-owned, **hardware-backed 2-step
verification**, owners ≤ 3, a separate release-manager role, verified
recovery contacts, no personal accounts. Store API credentials and the CRX
signing key never reach laptops, runners or repos — the key stays in
KMS/HSM with a rotation and revocation plan, the signing job is isolated
and approval-gated, and the manifest `key` (public half) is committed per
channel. Supply chain: frozen lockfile, `--ignore-scripts`, a cooldown for
fresh package versions, SCA, SBOM, bundle review for anything that executes
dynamic code, and a third-party library allowlist. Listing changes only
from reviewed Git state; alert on unexpected submissions or ownership
changes. Remote config and selectors are signed, schema-validated data with
no executable content. Compromise runbooks cover account takeover,
credential leak, key leak and malicious dependencies (Appendix E).

## 11. Observability and evidence (§9, §10)

Opt-in, policy-governed telemetry carries `channel`, `version`, Chrome
version, OS and policy hash, and reports SW restarts, RPC error codes,
storage migration outcomes, adapter match rates, permission grants and
update success. Store dashboards plus Chrome Browser Cloud Management
reports for enterprise fleets; a **version-distribution dashboard with
release markers** and alerts on old-version tails after security fixes.
Per release, the evidence bundle holds: ZIP hash and store submission IDs,
SBOM, provenance, test/e2e/policy/upgrade reports, the permission diff and
register update, listing/privacy diff, approvals (including security for
permission changes), canary results, the rollout log and the kill-switch
drill result.

## 12. The release graph (§11)

`forbidden` is the hard edge: a publish without approval, a rebuild after
tests, a permission change bundled with a hotfix, or remote code in the
package are each release-stopping findings, not style notes. The full graph
(`graph: extension-release`, nodes `build_test` → `permission_gate` →
`approve` → `upload_canary` → `canary_verify` → `upload_stable` → `staged`
→ {`released`, `contained`, `escalated`}) lives in the play's §11 and is
restated in
[`pipeline-publishing-and-evidence.md`](references/pipeline-publishing-and-evidence.md).

## 13. Agents and automation (§12)

Agents prepare the manifest/permission diff, justification drafts, listing
localization, release notes and checklists as PRs; agents never approve
submissions, never hold store roles, and never touch submission or
publishing credentials — those live in the protected job. Use the
feature-delivery graph with the security fan-out (`MASTER` §6.1–§6.2) for
permission, CSP, messaging-contract or update-feed changes.

## 14. Anti-patterns (§13)

Reject in review: uploading from a developer's machine or rebuilding after
tests; one extension ID or listing shared across channels; permission
increases bundled with bug fixes; personal publisher accounts, a single
owner, no hardware 2SV; API credentials on laptops or in repos; remote code,
obfuscation or undeclared data use; the self-hosted CRX key on CI runners;
no kill switch or remote-config fix path; skipping canary or trusted
testers; listing and privacy answers edited ad hoc; ignoring the
version-distribution tail after security fixes; rolling back by
unpublishing.

## 15. Definition of done (§14)

- **New channel/store (§14.1)**: separate item/ID/key, listing, endpoints,
  telemetry tags, permissions-register entry; publish job in a protected
  environment with scoped secrets, version monotonicity and hash equality
  checks; deferred/staged publishing configured; canary group defined;
  rollback = forward-fix + kill switch rehearsed; listing, privacy and
  justifications in Git with CODEOWNERS and CI consistency checks;
  dashboards and alerts for version distribution, errors, SW restarts and
  adapter match.
- **Per release (§14.2)**: version strictly increases; artifact hash
  recorded; SBOM/provenance attached; no source maps in the ZIP; permission
  diff clean or approved; packaged e2e, policy, upgrade, hostile-page,
  a11y and perf suites green; canary verified from the store in a clean
  profile; staged rollout gates configured; kill-switch drill passed this
  train; evidence sealed.
- **Quarterly (§14.3)**: rotate API credentials/keys, review publisher
  roles and 2SV, test account recovery; re-verify store policies and APIs,
  refresh lint rules, audit the permission register; rehearse
  key-compromise and takedown runbooks, review the old-version tail;
  review the admin guide, policy samples and update-feed health.

The full checklists, anti-pattern table and artifacts live in
[`review-checklist.md`](references/review-checklist.md); run
[`devops-extension-review`](../devops-extension-review/SKILL.md) against
them. The machine-checkable subset is codified in this repo's policy pack:
see [`lints/`](../../lints/engine.py) (rules `channel-item-separation`,
`extension-version-increases`, `deferred-publish`,
`store-credentials-scoped`, `kill-switch-declared`,
`permission-justifications`, `store-listing-code`, `bundle-no-remote-code`,
`bundle-no-source-maps`, `crx-update-feed-hardening`), each mapping 1:1 to
a section above.

## 16. Worked example

`examples/review-extension.md` is a full worked review of a flawed release
setup, produced with the [`devops-extension-review`](../devops-extension-review/SKILL.md)
skill. A compliant release-contract slice, as this repo's policy engine
reads it (§2, §3, §4.2, §6.3, §7 documents; validated by the rules above):

```yaml
# §2 separate channels, §7 register, §4.2 submission, §8 secrets, §6.3 keys.
channel: canary
name: Heimdall (canary)
key: MIIBojANBgkqhkiG9w0BAQEFAASC
---
name: Heimdall (canary)
permissions:
  - storage
  - scripting
---
permission_register:
  - permission: storage
    justification: >-
      Keeps the selector cache and the user's preferences locally.
  - permission: scripting
    justification: >-
      Runs the adapter on the sites the user allows, never on every page.
---
version: "1.9.2.17"
previous_version: "1.9.2.16"
---
store: cws
item: heimdall-canary
publish: deferred
---
publish_job:
  environment: extension-publish
  publish_type: deferred
  credentials:
    cws_refresh_token: env/extension-publish/cws_refresh_token
---
policy_keys:
  - KillSwitch
  - HeimdallHomepage
```

The distinct channel `key`, the permission register that covers every
declared permission, the four-part strictly increasing version, the deferred
submission, the environment-secret credential, and the kill switch in the
managed policy keys are requirements the engine enforces — not style
preferences.
