# Review checklist (play §13, §14)

Digest of
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
§13 (anti-patterns) and §14 (definition of done and checklists). The
[`devops-extension-review`](../../devops-extension-review/SKILL.md) and
[`devops-extension-port`](../../devops-extension-port/SKILL.md) skills
operationalize this digest.

## Anti-patterns (§13) — reject in review

| Anti-pattern | Why it fails |
|---|---|
| Uploading from a developer's machine; rebuilding after tests | Untested/unreviewed bytes |
| Sharing one extension ID/listing across channels | Cross-environment contamination |
| Bundling permission increases with bug fixes | Users/admins blocked or the extension disabled during incidents |
| Personal publisher accounts; single owner; no hardware 2SV | Account takeover/loss |
| API credentials on laptops or in repos | Credential theft |
| Remote code, obfuscation or undeclared data use | Policy rejection/takedown |
| Self-hosted CRX key on CI runners | Update hijack |
| No kill switch or remote-config fix path | Hours/days to contain issues |
| Skipping canary/trusted testers | Public regressions |
| Listing/privacy answers edited ad hoc | Misdeclaration and rejection |
| Ignoring the version-distribution tail after security fixes | Vulnerable old versions persist |
| Rolling back by "unpublishing" | Breaks users; not a recovery plan |

## Definition of done (§14)

### New channel/store DoD (§14.1)

- Separate item/ID/key, listing, endpoints, telemetry tags; registered in
  the permissions register.
- Publish job in a protected environment with scoped secrets; version
  monotonicity check; hash equality check.
- Deferred/staged publishing configured; canary group defined; rollback =
  forward-fix + kill switch rehearsed.
- Listing, privacy practices and permission justifications in Git with
  CODEOWNERS; CI consistency checks.
- Dashboards and alerts for version distribution, errors, SW restarts,
  adapter match; runbooks linked.

### Per-release checklist (§14.2)

- Version strictly increases; build artifact hash recorded;
  SBOM/provenance attached; no source maps in the ZIP.
- Permission diff clean or approved (register, security, admin
  communication).
- Packaged-app e2e, policy, upgrade, hostile-page, a11y and perf suites
  green.
- Canary verified from the store in a clean profile; staged rollout gates
  configured.
- Kill-switch drill passed this train; evidence sealed.

### Quarterly checklist (§14.3)

- Rotate API credentials/keys; review publisher roles and 2SV; test
  account recovery.
- Re-verify store policies/APIs; refresh lint rules; audit the permission
  register.
- Rehearse key-compromise and takedown runbooks; review the old-version
  tail.
- Review the enterprise admin guide, policy samples and update-feed
  health.

## The artifacts of record

A review asks for these by name; each is an artifact, not a sketch:

- **Channel inventory** (§2): per-channel item, ID/key, listing and
  endpoint — the contamination check.
- **Manifest/permission snapshot diff** (§3, Appendix B): the generated
  diff attached to the PR and the evidence bundle.
- **Evidence bundle** (§10, `DEVOPS` §8): ZIP hash with store submission
  IDs, SBOM, provenance, test/e2e/policy/upgrade reports, permission diff
  and register update, listing/privacy diff, approvals, canary results,
  rollout log, kill-switch drill result.
- **Listing tree** (§7): `store/<store>/<locale>/` with the single-purpose
  statement, justifications and privacy answers — reviewed code, not
  dashboard state.
- **Runbooks** (Appendix E): store rejection, takedown/suspension,
  publisher compromise, CRX key leak, malicious dependency, adapter
  breakage, Chrome regression.
- **Support matrix** (Appendix F): per-channel store/feed, audience,
  visibility, rollout, rollback, owner.

## Machine-checkable subset

The policy pack in [`lints/`](../../../lints/engine.py) proves, from
fixtures, that the mechanical rules fire:

| Rule | Play section |
|---|---|
| `bundle-no-remote-code` | §3, preamble rule 7, §13 remote-code row |
| `bundle-no-source-maps` | §3, §14.2 |
| `channel-item-separation` | §2, preamble rule 3, §13 contamination row |
| `extension-version-increases` | §3, §4.2, Appendix D |
| `permission-justifications` | §7, Appendix B, preamble rule 2 |
| `deferred-publish` | §4.2, D7, §11 |
| `store-credentials-scoped` | §8, preamble rule 5, §13 credentials row |
| `crx-update-feed-hardening` | §5, Appendix C |
| `store-listing-code` | §7, D8, preamble rule 6 |
| `kill-switch-declared` | §6.3, D9 |

Every rule maps 1:1 to a play section and ports to a CI gate; the harness
is the proof the rules fire. Everything else in this digest needs a human
reading — drills, approvals, timelines, evidence.

## Working a review diff (§13, §14)

Run the mechanical layer first (`python3 lints/engine.py <files>` — the
table above is what fires), then read what the engine cannot see: whether
approvals happened, whether the canary window ran, whether the kill switch
was drilled, whether the listing answers match the built manifest. Rank by
the review skill's priority order, group repeats, cite `file:line` plus
the play section on every finding, and end with the rules the setup
already satisfies. A release checklist whose kill-switch drill row is
unmarked is a release under remediation, not a ship verdict.

## Evidence the checklist produces

Each DoD line leaves an artifact, and the quarterly review re-runs against
artifacts, not intentions: the kill-switch drill stores its evidence
(date, channel, observed containment), the store-rejection trail carries
the reviewer message and the lint test it produced, the credential
rotation calendar is checked against last-rotated dates, and the
old-version tail report precedes the promote decision. A checklist row
without its artifact is a §13-adjacent finding — the same logic as a
"tested" kill switch that was never fired.
