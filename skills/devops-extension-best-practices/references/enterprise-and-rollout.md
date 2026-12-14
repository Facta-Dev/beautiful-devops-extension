# Enterprise distribution, rollout, containment (play §5–§6, Appendices C–F)

Digest of
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
§5 (enterprise distribution), §6 (rollout, health gates and containment)
and Appendices C, E and F. The
[`devops-extension-port`](../../devops-extension-port/SKILL.md) skill
migrates existing enterprise paths onto this digest.

## Enterprise distribution (§5)

| Channel | How | Notes |
|---|---|---|
| **Private CWS listing** (trusted testers, domain or group visibility) | Admin force-installs the item by ID via `ExtensionInstallForcelist`/`ExtensionSettings` with the CWS update URL | Store-managed updates; staged rollout and review still apply |
| **Public CWS listing + admin policy** | Force-install/pin to toolbar; `runtime_blocked_hosts`, `blocked_permissions` | Admins control hosts and permissions at runtime |
| **Self-hosted CRX + update manifest** | `update_url` in the policy (`<id>;https://updates.example.com/ext/updates.xml`); CRX3 signed with **our private key** (HSM); HTTPS hosting; staged rollout by serving different manifests per OU/cohort | Required when store-hosted updates are disallowed; we own update safety |
| **Chrome Enterprise Core / Google Admin console** | Fleet management, OU-based rollout, reports | Staged policy rollout by OU mirrors canary → fleet |

### The self-hosted feed (Appendix C)

`gupdate` XML with `appid`, `codebase` (HTTPS URL to the CRX), `version`
and `hash_sha256`; the CRX is signed, the feed is served from a hardened
CDN with cache rules and monitored. Non-negotiables: **downgrade
protection** (never serve a lower version than the latest approved),
**key custody** (the signing key in KMS/HSM with rotation and revocation
plans), and a **kill switch unaffected by update availability**.
`ExtensionSettings` and `3rdparty` managed-storage JSON/ADMX examples ship
in the admin guide.

## Rollout stages (§6.1)

| Stage | Population | Exit criteria |
|---|---|---|
| **Canary** | Trusted testers / pilot OU (≥ 1–2 days, ≥ N active users) | No P1/P2 defects; error and SW-restart rates within thresholds; adapter match rate stable |
| **Staged public/fleet** | 5% → 25% → 50% → 100% (store percentage rollout or OU-by-OU policy) | Gates at each step; bake times; reviews/support tickets monitored |
| **Full** | 100% | Post-release verification complete |

Thresholds are starting points to calibrate; the play marks store-specific
rollout controls `(verify)`.

## Health gates (§6.2) — automatic alert, human halt

Extension error rate per version; **service-worker crash/restart counts**;
message-protocol validation failures; SDK/API error rates by extension
version; **adapter match failure rate** per target site; content-script
exceptions; `upgrade-required` rates; policy-application failures (managed
storage invalid); uninstall rate and store ratings/reviews keywords;
enterprise support tickets. **Missing telemetry halts promotion** — a
channel without its fleet metrics does not advance.

## Containment toolbox (§6.3)

| Tool | Use |
|---|---|
| **Kill switch** (managed policy `KillSwitch`, signed remote config) | Disable page interaction/sync within minutes without a store release |
| **Feature flags / remote selector config (data only)** | Fix adapter breakage after a target site changes |
| **Backend gates** | Reject incompatible/insecure versions with `upgrade-required`; server-side mitigations |
| **Forward-fix release** | New higher version with the revert; request expedited review if available |
| **Halting a staged rollout** | Stop increasing the percentage; if a pause control is unavailable, publish a fix or use the kill switch `(verify store controls)` |
| **Self-hosted feed** | Serve the known-good version/pin; never serve lower than installed unless a deliberate, tested downgrade procedure exists |

Stores cannot roll back (preamble rule 1): the rollback is the **forward
fix**, and the containment that does not wait for a review is the **kill
switch**. Unpublishing breaks users and is not a recovery plan.

## Permission changes (§6.4) — special procedure

1. Announce to admins (changelog + admin guide) **at least one release
   ahead**.
2. Ship permission changes **alone** — no urgent fixes bundled with them
   (users/admins may be prompted or the extension disabled until they
   accept).
3. Canary with trusted testers first; provide `ExtensionSettings` guidance
   so admins can **pre-approve**.
4. Monitor disable/uninstall spikes after rollout; record approvals in the
   register.

## Runbooks (Appendix E)

```text
Store rejection: read reviewer message → fix cause or answer with evidence → don't resubmit blindly → add a lint/test to catch it.
Takedown/suspension: contact store support with evidence → keep the kill switch ready → communicate to admins → remediate and resubmit.
Publisher account compromise: revoke API credentials, rotate roles/2SV, audit recent submissions/listing changes, verify live version hashes, publish a clean higher version, enable monitoring, incident report.
CRX key leak: revoke/rotate key and manifest key pins where applicable, re-issue signed updates from the new key via a coordinated policy change, notify admins.
Malicious dependency: kill switch if needed, rebuild without it, publish forward-fix, audit SBOM, advisory.
Adapter breakage after a site change: push a validated remote selector update (data), then ship a code fix in the next train.
Chrome regression: pin min versions in policy guidance, hotfix workaround, track upstream bug.
```

## Support matrix (Appendix F)

| Channel | Store/feed | Audience | Visibility | Rollout | Rollback | Owner |
|---|---|---|---|---|---|---|
| canary | CWS private (trusted testers) | pilot/OU | private | 100% of testers | forward-fix + kill switch | extension |
| stable | CWS public/unlisted | all | public | 5→25→50→100 | forward-fix + kill switch | extension |
| edge | Edge Add-ons | all | public | per store | forward-fix | extension |
| enterprise-self | self-hosted CRX feed | regulated fleets | policy | by OU/manifest | serve known-good/pin | platform |

## Machine-checkable subset

The policy pack in [`lints/`](../../../lints/engine.py) proves the feed and
containment rules fire:

| Rule | Play section |
|---|---|
| `crx-update-feed-hardening` | §5, Appendix C (HTTPS codebase + `hash_sha256`) |
| `kill-switch-declared` | §6.3, D9 (KillSwitch in the managed policy keys) |

Rollout gates, containment drills and runbook rehearsal are evidence work —
humans read those artifacts, the engine proves the static half.
