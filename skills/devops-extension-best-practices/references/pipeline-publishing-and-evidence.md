# Pipeline, publishing, the release graph and evidence (play §4, §10, §11, Appendices A–B)

Digest of
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
§4 (pipeline and publishing), §10 (evidence), §11 (the release graph) and
Appendices A–B. The
[`devops-extension-review`](../../devops-extension-review/SKILL.md) skill
audits a release setup against this digest; the port skill migrates an
existing pipeline onto it.

## Gates (§4.1) — all blocking

| Gate | Source |
|---|---|
| Typecheck, lint, architecture rules (`chrome` only in `platform/`, layers) | `CHROME_EXTENSION` §3, §17 |
| Unit, ViewModel, contract (message protocol), integration (SW lifecycle, storage migrations from every released fixture) | `CHROME_EXTENSION` §17 |
| E2E in real Chrome with the **packaged ZIP** (popup, side panel, options, content scripts on fixture sites, policy tests with managed storage, upgrade N-1 → N, SW termination mid-flow, hostile-page tests) | `CHROME_EXTENSION` §17 |
| **Permission diff gate**: any new/changed `permissions`, `host_permissions`, `optional_*`, `content_scripts.matches`, `externally_connectable`, `web_accessible_resources` fails CI unless the permission register, justification text and security review are updated | `CHROME_EXTENSION` §5.2 |
| CSP/remote-code scan, dependency/SCA, secrets scan, SAST | `SECURITY` §11 |
| Accessibility (axe on UI surfaces), i18n completeness, size/performance budgets (SW cold start, content-script size) | `UI_UX`, `CHROME_EXTENSION` §16 |
| Store-policy lint: single-purpose statement present, privacy answers match behavior, no obfuscation, listing assets present | §7 |

## Publish job (§4.2)

The protected-environment chain, human-approved:

```text
build/test (once) → artifact hash H → sign/attest/SBOM → approve
(release owner; security if permissions changed) → upload ZIP to the CWS
canary item, publish DEFERRED → wait for approval → install from the store
in a clean profile → e2e on the store-delivered build → upload the same ZIP
(stable item / Edge / AMO) → submit → after approval start the staged
rollout → gates → 100% → seal evidence
```

- **Chrome Web Store API** (v2 `(verify)`): publisher service account or an
  OAuth client + refresh token stored as environment secrets; operations:
  upload package, publish (default vs staged/deferred), fetch item status,
  cancel submission. **Deferred publishing** keeps approved versions
  unpublished until go-live is triggered.
- **Edge Add-ons API**: client ID + API key as environment secrets;
  upload/publish/status; same package, separate listing and review.
- **Firefox AMO**: `web-ext sign --channel=listed|unlisted` with API
  key/secret (JWT); listed requires source submission when code is
  minified or bundled.
- **Idempotence and safety**: the job reads the current live version and
  refuses a non-increasing version; records submission IDs; polls status
  with timeouts; on rejection it stops and files an incident with the
  reviewer message — never a blind resubmit (Appendix E's store-rejection
  runbook).
- Listing edits the API does not cover are applied via the dashboard from
  Git-reviewed text using a checklist (no ad-hoc edits, §13).

## The release graph (§11)

```yaml
graph: extension-release
version: 1
state: { version, zip_sha256, permission_diff, listing_diff, store_submissions, canary_result, rollout_percent }
nodes:
  build_test:    { type: deterministic, runs: [unit, contract, e2e_packaged, policy, upgrade, hostile_page, a11y, perf, bundle_scan] }
  permission_gate: { type: deterministic, rule: fail_if_permissions_changed_without_register_and_security_review }
  approve:       { actor: human, authority: release_owner, plus: security_if_permissions_changed }
  upload_canary: { type: deterministic, store: cws_private_trusted_testers, publish: deferred }
  canary_verify: { type: deterministic, steps: [install_from_store_clean_profile, e2e, telemetry_health_24h] }
  upload_stable: { type: deterministic, stores: [cws, edge, amo_if_supported], publish: deferred }
  staged:        { type: analysis, steps: [5, 25, 50, 100], gates: [errors, sw_restarts, adapter_match, api_errors, uninstall_rate] }
  contain:       { type: deterministic, actions: [kill_switch, remote_config_fix, forward_fix_release] }
terminals: { released: stable_100_verified, contained: gate_failure_handled, escalated: human_decision }
forbidden: [publish_without_approval, rebuild_after_test, permission_change_bundled_with_hotfix, remote_code]
```

The `approve` node is a human actor with release-owner authority plus
security when permissions changed — agents prepare, humans approve (§12).
`forbidden` is the hard edge of the pipeline.

## Workflow skeleton (Appendix A — verify store API specifics)

```yaml
name: extension-release
on: { push: { tags: ["ext/v*"] } }
permissions: {}
jobs:
  build-test:
    runs-on: ubuntu-24.04
    permissions: { contents: read, id-token: write, attestations: write }
    steps: [checkout, setup-node-pnpm, install-frozen, typecheck-lint-arch, unit-contract-integration, build-zip(channel matrix), bundle-scan, permission-diff-gate, e2e-packaged(chrome stable+min), sbom, attest, upload-artifact]
  publish-canary:
    needs: build-test
    environment: extension-publish            # required reviewers; secrets: CWS credentials (scoped), EDGE_*, AMO_*
    permissions: { contents: read }
    steps:
      - download-artifact
      - run: ./scripts/verify-hash.sh && ./scripts/assert-version-increases.sh
      - run: ./scripts/cws-upload.sh --item "$CWS_CANARY_ITEM" --zip dist/ext-canary.zip --publish-type deferred
      - run: ./scripts/cws-wait-review.sh --item "$CWS_CANARY_ITEM" --timeout 48h
  verify-canary:
    needs: publish-canary
    steps: [install-from-store-clean-profile, e2e-smoke, wait-telemetry-window, gate]
  publish-stable:
    needs: verify-canary
    environment: extension-publish-prod       # second approval
    steps: [cws-upload-stable-deferred, edge-upload, amo-sign-if-supported, wait-review, start-staged-rollout 5%, watch-gates, promote-or-contain, seal-evidence]
```

Two protected environments (`extension-publish` for canary,
`extension-publish-prod` with a required second reviewer for stable) are the
human-approval implementation of §4.2.

## Permission diff gate (Appendix B — outline)

```text
inputs: previous released manifest snapshot, new generated manifest
compare: permissions, optional_permissions, host_permissions,
  optional_host_permissions, content_scripts[*].matches/world,
  externally_connectable, web_accessible_resources,
  content_security_policy, incognito, minimum_chrome_version
rule: any addition/broadening → require (1) permissions-register diff with
  justification, (2) security approval label, (3) admin changelog entry,
  (4) separate release (no bug-fix bundling)
output: markdown report attached to the PR and to the evidence bundle
```

The comparison runs against the **previously released** snapshot — the same
artifacts the build produces per channel (§3) — so a broadening never
reaches review undocumented.

## Evidence per release (§10)

The evidence bundle holds: ZIP hash and store submission IDs, SBOM,
provenance, test/e2e/policy/upgrade reports, the permission diff and
register update, the listing/privacy diff, approvals (including security
for permission changes), canary results, the rollout log, and the
kill-switch drill result (`DEVOPS` §8). CRA applicability for distributed
extensions is assessed with counsel: reporting obligations from 2026-09-11,
most others from 2027-12-11.

## Machine-checkable subset

The policy pack in [`lints/`](../../../lints/engine.py) proves the
publish-side rules fire:

| Rule | Play section |
|---|---|
| `deferred-publish` | §4.2, D7, §11 |
| `extension-version-increases` | §4.2 live-version refusal, Appendix D |
| `store-credentials-scoped` | §8, preamble rule 5 |
| `permission-justifications` | §7 register row, Appendix B |
| `kill-switch-declared` | §11 contain node, §6.3, D9 |

Everything else in this digest needs a human reading — approvals, canary
review windows, submission-ID records, the reviewer message trail.
