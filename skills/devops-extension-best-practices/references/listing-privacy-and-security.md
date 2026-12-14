# Listing, privacy and security (play §7–§9)

Digest of
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
§7 (listing, privacy and compliance as code), §8 (security and secrets) and
§9 (observability). The
[`devops-extension-review`](../../devops-extension-review/SKILL.md) skill
audits a release setup against this digest.

## Listing, privacy and compliance as code (§7)

```text
store/
├── chrome/{en,es,pt-BR,…}/ name.txt  short_description.txt  description.md
│   single_purpose.md  permission_justifications.md  privacy_practices.yaml
│   screenshots/  promo/
├── edge/…   firefox/…
├── privacy/ data_inventory.md  privacy_policy_url  limited_use_statement.md
└── changelog/ user_facing.md  admin_facing.md   (permission changes, policy keys, deprecations)
```

- **Listing, privacy answers and permission justifications are code**
  (preamble rule 6): diffed and reviewed with the permission register, with
  privacy/security CODEOWNERS, and **checked against actual behavior in
  CI** — the manifest, the telemetry config, the network allowlist.
- **Single purpose** statement: one honest sentence of what the extension
  does; it anchors the store's policy review.
- **Permission justifications**: one per permission/host pattern, reusing
  `docs/permissions-register.md` (Appendix B's pipeline pairs the register
  with the manifest diff).
- **Privacy practices** answers: data types collected, purposes, and
  certifications such as **limited use** — accurate to the build, not to
  the marketing page.
- **Policy checklist per release**: no remote code, no obfuscation,
  accurate description, working support/privacy URLs, accessible UI, no
  misleading install flows, data-use disclosure matches the build
  (`CHROME_EXTENSION` §14 for in-product permission/data explanations).
- **Localization**: listing text and in-product strings ride a pipeline;
  screenshots per locale/theme generated with Playwright.
- **Review timelines** (hours to days; longer with broad hosts or sensitive
  permissions) are planned into the train; high-risk changes go first to
  canary. Listing edits the store API does not cover go through the
  dashboard from Git-reviewed text with a checklist (§4.2) — ad-hoc edits
  are the "misdeclaration and rejection" anti-pattern.

## Security and secrets (§8)

| Item | Handling |
|---|---|
| **Publisher accounts** | Group publisher; organization-owned; **hardware-backed 2-step verification**; owners ≤ 3; separate release-manager role; recovery contacts verified; no personal accounts |
| **CWS API credentials** | Service account/OAuth refresh token in the protected `extension-publish` environment; scoped to the publisher; rotated; usable only by the publish job |
| **Edge/AMO credentials** | Environment secrets, rotated, least privilege |
| **CRX signing key** (self-hosted) | HSM/KMS, never on runners or laptops; signing job isolated and approval-gated; rotation and revocation plan; public key pinned in the manifest `key` per channel |
| **Manifest `key` (public)** | Committed per channel to keep IDs stable (dev/staging/canary); the published CWS item's ID is store-controlled |
| **Supply chain** | Frozen lockfile, `--ignore-scripts`, cooldown for fresh package versions, SCA, SBOM, bundle review for libraries that execute dynamic code; third-party library allowlist |
| **Listing tampering** | Listing changes only from reviewed Git state; publisher audit log monitored; alerts on unexpected submissions/ownership changes |
| **Remote config/selectors** | Signed, schema-validated data; no executable content (`CHROME_EXTENSION` §9.2) |

Compromise runbooks: store account takeover, API credential leak, CRX key
leak, malicious dependency (Appendix E). Store accounts are crown jewels
(preamble rule 5); API credentials appear only as environment secrets in
the protected job.

## Observability (§9)

- **Telemetry**: opt-in / policy-governed, versioned, redacted fields
  (D11), carrying `channel`, `version`, Chrome version, OS and policy
  hash; reports SW restarts, RPC error codes, storage migration outcomes,
  adapter match rates, permission grants, update success.
- **Store dashboards**: weekly users, installs/uninstalls, ratings and
  reviews, crash stats when the store offers them; **Chrome Browser Cloud
  Management** reports for enterprise fleets (versions, policy state).
- **Version distribution** dashboard with release markers; alerts on the
  old-version tail after a security fix — vulnerable old versions persist
  until someone watches for them.
- Admin diagnostics bundle (`CHROME_EXTENSION` §12.5) referenced in support
  runbooks.
- **Missing telemetry halts promotion** (§6.2): the observability rows and
  the rollout gates are one system, not two.

## Machine-checkable subset

The policy pack in [`lints/`](../../../lints/engine.py) proves the listing
and credential rules fire:

| Rule | Play section |
|---|---|
| `store-listing-code` | §7, D8, preamble rule 6 |
| `permission-justifications` | §7, Appendix B, preamble rule 2 |
| `store-credentials-scoped` | §8, preamble rule 5 |

Consistency-between-answers-and-behavior needs a human reading — the engine
proves the files exist and the secrets are references, not that the
answers are honest.
