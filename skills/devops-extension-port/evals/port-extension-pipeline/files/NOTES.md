# Team runbook (how releases actually run)

- One extension ID serves canary and stable; QA installs it from the
  dashboard link.
- Versions: the release manager bumps the number by hand in the dashboard
  before upload; nobody tracks which build matches which tag.
- Publishing: dashboard upload + publish, from the release manager's
  laptop, right after the smoke test.
- Credentials: the CWS refresh token lives in a shared password note with
  the whole team's access.
- Listings: store text and privacy answers are edited in the dashboard
  when someone notices they are stale; there is no single-purpose
  statement on file.
- Permissions: each new permission just gets toggled before upload; admins
  find out from the store update.
- Telemetry: none. The last adapter breakage (a target site changed its
  markup) took two days to contain because the only lever was shipping a
  new version through review again.
- Enterprise: three customers force-install via `ExtensionInstallForcelist`
  against the private listing.
