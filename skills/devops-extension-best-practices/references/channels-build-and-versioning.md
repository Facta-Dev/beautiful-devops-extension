# Channels, build, versioning and packaging (play §1–§3, Appendix D)

Digest of
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
§1 (decisions), §2 (channels, IDs, environments), §3 (build, versioning,
packaging) and Appendix D (the version scheme). The
[`devops-extension-review`](../../devops-extension-review/SKILL.md) and
[`devops-extension-port`](../../devops-extension-port/SKILL.md) skills
operationalize this digest.

## Decisions up front (§1)

The play opens with an ADR table. Record each before the first publish:

| # | Decision | Play recommendation |
|---|---|---|
| D1 | Primary store | Chrome Web Store (public, unlisted or private by audience) |
| D2 | Additional stores | Edge Add-ons (same Chromium package, own listing/API); AMO only when a Firefox build is supported; Safari by ADR |
| D3 | Enterprise distribution | Private CWS listing (trusted testers/domain/group) as default; self-hosted CRX + update manifest where policy forbids store-hosted updates |
| D4 | Channels | `dev` (local), `staging` (internal), `canary` (trusted testers/pilot OU), `stable` (public/fleet); separate IDs via `key` |
| D5 | Versioning | 4-part `MAJOR.MINOR.PATCH.BUILD`, build from CI, `version_name` human-readable, tag-tied |
| D6 | Publishing automation | CI publishes through store APIs from a protected environment after human approval |
| D7 | Rollout | Trusted testers → staged percentage → 100% with health gates; deferred publish |
| D8 | Listing as code | `store/<store>/<locale>/` metadata, privacy practices, permission justifications, assets |
| D9 | Kill switch | Managed policy `KillSwitch` + signed remote config, tested every train |
| D10 | Signing | Store-managed signing for listed stores; CRX3 with our key (HSM-held) only for self-hosted feeds |
| D11 | Telemetry | Opt-in, policy-governed, versioned, redacted |

## Channels, IDs and environments (§2)

| Channel | Audience | ID/key | API endpoint | Store/visibility |
|---|---|---|---|---|
| dev | Developers (unpacked) | Dev key | Local/preview API | None |
| staging | Internal QA | Staging key | Staging API | Private (trusted testers) or self-hosted CRX |
| canary | Pilot users/OU, internal dogfood | Canary key | Production API (pilot tenants/flags) | CWS trusted testers / private group |
| stable | Public/enterprise fleets | Stable key (the published item's ID) | Production API | CWS public/unlisted/private; Edge; AMO |

Rules: each channel is its **own store item** (own listing, own ID, own
permissions-register entry); never reuse an ID across channels; endpoints
are baked per channel and validated against policy allowlists; telemetry
carries `channel` and `version`. The `key` field keeps dev/staging/canary
IDs stable across builds; the published stable item's ID is store-controlled
(§8 manifest `key` row).

## Build (§3)

- `pnpm`/Node pinned, frozen lockfile, `--ignore-scripts`, WXT (or Vite)
  per channel.
- The manifest and **permission/host snapshot are generated and diffed** on
  every build — the diff is the input to the permission gate (Appendix B).
- `minimum_chrome_version` set to the oldest supported release, including
  Chrome Enterprise Extended Stable.

## Versioning (§3, Appendix D)

| Field | Example | Rule |
|---|---|---|
| `version` | `1.9.2.17` | MAJOR.MINOR.PATCH.BUILD, each ≤ 65535; strictly increasing per item |
| `version_name` | `1.9.2 (canary)` | Human readable |
| Tag | `ext/v1.9.2` | Source of MAJOR.MINOR.PATCH; BUILD from the CI run counter |
| Channel IDs | dev/staging/canary/stable | Separate `key` per channel; separate store items |

Every upload must be strictly higher than **any previously uploaded
version, including rejected ones** — a store rejection is still an upload.

## Package (§3)

- Deterministic ZIP: sorted entries, fixed timestamps, reproducible on
  rebuild verification.
- **No source maps and no dev files** in the package; only required assets
  and locales.
- Bundle scan: no `eval`, no `new Function`, no remote script URLs —
  no remote code **ever** (preamble rule 7); remote data only, validated
  and signed.
- CSP check and a size budget; SW cold-start and content-script size gates
  come from the pipeline (§4.1).

## Attachments (§3)

SHA-256 of the artifact, SBOM (CycloneDX, including bundled libraries),
provenance attestation, scan results. Source maps are uploaded **privately
to the error tracker** with the release name, never packaged.

## Firefox (§3)

When supported: a separate target from the same source, `web-ext lint`,
and AMO's **source-code submission** — the unminified source plus
reproducible build instructions — archived with the release.

## Machine-checkable subset

The policy pack in [`lints/`](../../../lints/engine.py) proves, from
fixtures, that the mechanical rules fire:

| Rule | Play section |
|---|---|
| `channel-item-separation` | §2, preamble rule 3 |
| `extension-version-increases` | §3, §4.2, Appendix D |
| `bundle-no-remote-code` | §3, preamble rule 7 |
| `bundle-no-source-maps` | §3, §14.2 |
| `crx-update-feed-hardening` | §5, Appendix C |

Every rule maps 1:1 to a play section and ports to a CI gate or a store
lint; the harness is the proof the rules fire. Everything else here needs a
human reading — reproducibility drills, endpoint hygiene, store policy
state.
