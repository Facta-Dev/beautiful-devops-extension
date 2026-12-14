<!-- Example artifact. This is a full worked review produced with the
     devops-extension-review skill on a deliberately flawed, plausible
     extension release setup (the kind of input in
     skills/devops-extension-review/evals/). It shows the report shape and
     the ranking, not a review of code that exists in this repo. The code
     blocks quote the reviewed files and are deliberately non-compliant;
     they carry skip reasons in scripts/examples.json. -->

# Review: Heimdall release setup (`release-state.yaml`, `publish-job.yaml`, `updates.xml`, `store/chrome/en`, `ext/bundle.js`, `containment.yaml`)

Scope: the release documents one contractor sprint produced for a Chrome
Web Store extension — a channel/version/permission state file, a publish
job, a self-hosted update manifest, one store listing directory, one
packaged bundle, and the admin policy keys. Reviewed against
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md);
`§N` cites its sections. The policy engine (`python3 lints/engine.py`) was
run on all six surfaces; every engine report appears as a finding below.
No files were modified.

Verdict: **not shippable in this state.** Finding 1 is remote code in the
package — a policy-rejection and takedown class. Finding 2 is a store API
credential sitting in a repo file. Findings 3–7 break the delivery
baseline: byte identity, channel separation, version monotonicity, the
permission register, and the update feed. The listing gaps (8) and the
missing kill switch (9) are the §13 anti-pattern rows the stores' own
reviews would find.

## Must fix

### 1. The packaged bundle executes remote code — `ext/bundle.js:4-8` (§3, preamble rule 7, §13)

```js
import { runAdapter } from "./adapter.js";

export function main(raw) {
  if (raw.dynamic) {
    eval(raw.expression);
  }
  const shell = document.createElement("div");
  shell.innerHTML = '<script src="https://cdn.partner.example/inject.js"></script>';
  return runAdapter(shell, raw);
}
```

`eval()` and a remote `<script src>` in the shipped bundle are the
remote-code row of §13: policy rejection or takedown, and the exact class
the bundle scan gate (§4.1) exists to stop. Remote *data* is allowed;
remote *code* never is (preamble rule 7). Fix: build the dynamic behavior
in at build time (a signed remote-config data file with schema validation
carries anything that must change at runtime), let the CSP check and the
bundle scan fail the build here, and re-review every adapter path for
other code-synthesis patterns.

### 2. A store API credential is committed to the repo — `publish-job.yaml:5` (§8, preamble rule 5, §13)

```yaml
publish_job:
  environment: extension-publish
  credentials:
    cws_refresh_token: ya29abcdefGHIJKLmnop
  publish_type: default
```

The CWS refresh token value in the tree is the credentials-in-repos row of
§13: credential theft and publisher-account takeover. Fix: move the value
to the protected `extension-publish` environment's secrets, resolve it in
the job as an `env/<name>` reference, treat the committed value as
compromised and rotate it, and revoke every copy of the note or terminal
that ever held it. The same file has a second finding below (3).

### 3. The submission publishes `default`, not deferred — `publish-job.yaml:6` (§4.2, D7, §13)

Same file: `publish_type: default` hands go-live to the store review
queue. §4.2 publishes deferred so the release triggers go-live when the
backend is ready, and the job carries the safety checks with it (hash
equality before upload, version monotonicity, recorded submission IDs,
poll-with-timeout, rejection → incident). Fix: set deferred publishing on
every submission and add the four checks before the first real upload
(§14.1).

## Should fix

### 4. One extension key serves two channels — `release-state.yaml:6` (§2, preamble rule 3, §13)

```yaml
channel: stable
name: Heimdall (stable)
key: MIIBojANBgkqhkiG9w0BAQEFAASC
```

The canary document at `release-state.yaml:1-3` carries the same key:
cross-environment contamination, the shared-ID row of §13. Each channel is
its own store item with its own committed `key`, listed on its own
permissions-register entry (§8's manifest `key` row covers where the key
lives for dev/staging/canary; the published stable item's ID is
store-controlled). Fix: mint one key per channel, commit it per channel,
and give each item its own register entry.

### 5. The next upload's version is below the live one — `release-state.yaml:10-11` (§3, §4.2, Appendix D)

```yaml
version: "1.9.2.15"
previous_version: "1.9.2.17"
```

Two violations in one pair: the version is **not strictly increasing**
(store refuses the upload), and the scheme shows the fragility the CI
counter exists to remove — `MAJOR.MINOR.PATCH.BUILD` with BUILD from the
CI run counter, tag `ext/v1.9.2` for the base, each part ≤ 65535
(Appendix D). Every upload, including rejected ones, must increase the
item's version. Fix: drive versions from the tag + CI counter and put the
assert-version-increases check in the publish job.

### 6. New permissions ship with no register entries — `release-state.yaml:14-21` (§7, Appendix B, preamble rule 2)

The snapshot declares `tabs`, `cookies` and the
`https://api.heimdall.example/*` host pattern; the register carries only
`storage`. Appendix B's gate fails this: any addition or broadening
requires the permission-register diff with justification, a security
approval label, an admin changelog entry, and a **separate release** — no
bug-fix bundling (§6.4). Fix: one justification per permission/host
pattern in the register (reusing `docs/permissions-register.md`), the
security review, and the admin announcement at least a release ahead.

### 7. The self-hosted feed serves HTTP without a hash — `updates.xml:4` (§5, Appendix C)

```xml
<updatecheck codebase="http://updates.example.test/ext/heimdall-1.9.2.15.crx" version="1.9.2.15" />
```

An `http://` `codebase` and no `hash_sha256` on the served CRX breaks the
feed's hardening row: HTTPS-only hosting, a SHA-256 per served CRX,
downgrade protection (never serve lower than the latest approved), and the
signing key in HSM (§5). Fix the manifest and verify the CDN's cache and
monitoring rules against Appendix C before the enterprise cohorts lean on
the feed again.

## Consider

### 8. The store listing is dashboard state, not code — `store/chrome/en` (§7, D8, preamble rule 6)

The directory holds `name.txt` and `description.md` only. §7 carries the
single-purpose statement, permission justifications, privacy practices and
screenshots per store and locale as reviewed files with CODEOWNERS,
checked against actual behavior in CI — ad-hoc edits are the
misdeclaration-and-rejection anti-pattern. Fix: write
`single_purpose.md`, `permission_justifications.md` and
`privacy_practices.yaml` from the honest behavior of this build, then run
the store-policy lint in CI.

### 9. The managed policy keys omit the containment switch — `containment.yaml:2-4` (§6.3, D9, §13)

```yaml
policy_keys:
  - HeimdallHomepage
  - TelemetryEnabled
```

No `KillSwitch` key: the containment toolbox starts there, because the
kill switch disables page interaction within minutes without a store
release, and the remote-config path is its second lever. Without it, the
containment story is "ship another version through review" — the §13
no-kill-switch row, hours or days of exposure. Fix: add the switch,
schema-validate the remote config (signed data, no executable content),
and drill it this train (§14.2).

### 10. Rollout gates have nothing to gate on (§6.2, §9)

No telemetry fields for the fleet health signals (per-version errors, SW
restarts, adapter match rate, uninstall rate) appear anywhere in the
setup. §6.2 is explicit: **missing telemetry halts promotion** — without
the fields, no staged percentage can be governed and no version-distribution
tail can be watched. Fix: the opt-in, policy-governed fields first, then
the staged rollout plan.

## What the release setup already does well

- The `storage` permission has a real register justification — the
  register pattern itself exists, it just was not completed (finding 6).
- The publish job already runs in the protected `extension-publish`
  environment; moving the credential values (finding 2) completes the
  perimeter rather than starting it.
- The channel documents are per-channel state with committed keys at all —
  the separation of finding 4 was one key away from correct.
- The update manifest exists with a version and `appid` — the feed's shape
  is Appendix C's; HTTPS and the hash close it.
