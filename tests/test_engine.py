#!/usr/bin/env python3
"""Tests for lints/engine.py — the policy engine."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "lints" / "engine.py"


def load_engine():
    spec = importlib.util.spec_from_file_location("devops_engine", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load %s" % SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


engine = load_engine()

SUBMISSION = """\
store: cws
item: heimdall-canary
publish: deferred
"""

CHANNEL = """\
channel: canary
name: Heimdall (canary)
key: MIIBojANBgkqhkiG9w0BAQEFAASC
"""

MANIFEST_SNAPSHOT = """\
name: Heimdall (canary)
permissions:
  - storage
"""

REGISTRY_ENTRY = """\
permission_register:
  - permission: storage
    justification: keeps preferences locally
"""

BASELINE_RULES = {
    "bundle-no-remote-code",
    "bundle-no-source-maps",
    "channel-item-separation",
    "extension-version-increases",
    "permission-justifications",
    "deferred-publish",
    "store-credentials-scoped",
    "crx-update-feed-hardening",
    "store-listing-code",
    "kill-switch-declared",
}


def findings_for(text: str) -> list:
    return engine.scan_text(text, "test.yaml")


def rules_hit(text: str) -> set:
    return {f.rule for f in findings_for(text)}


class RuleTableTest(unittest.TestCase):
    def test_every_rule_has_id_section_and_fixtures(self):
        ids = [r.id for r in engine.RULES]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), BASELINE_RULES)
        for rule in engine.RULES:
            self.assertTrue(rule.section.startswith("DEVOPS_CHROME_EXTENSION"))
            self.assertTrue(rule.summary.strip())
            for label in ("failing", "passing"):
                fixtures = REPO_ROOT / "lints" / "fixtures" / rule.id / label
                self.assertTrue(
                    fixtures.is_dir(), "%s/%s missing" % (rule.id, label)
                )

    def test_findings_carry_rule_id_path_and_line(self):
        findings = findings_for(SUBMISSION + CHANNEL)
        for finding in findings:
            self.assertIn(finding.rule, BASELINE_RULES | {"yaml-parse"})
            self.assertTrue(finding.path)
            self.assertGreaterEqual(finding.line, 1)


class PublishJobRulesTest(unittest.TestCase):
    def test_default_publish_fires_and_deferred_is_silent(self):
        self.assertIn("deferred-publish", rules_hit(
            SUBMISSION.replace("deferred", "default")))
        self.assertIn("deferred-publish", rules_hit(
            "store: edge\nitem: heimdall-edge\n"))
        self.assertNotIn("deferred-publish", rules_hit(SUBMISSION))
        self.assertNotIn("deferred-publish", rules_hit(
            SUBMISSION.replace("publish: deferred", "publish: staged")))

    def test_publish_job_marker_supports_publish_type(self):
        literal = """\
publish_job:
  environment: extension-publish
  publish_type: default
"""
        self.assertIn("deferred-publish", rules_hit(literal))
        self.assertNotIn(
            "deferred-publish", rules_hit(literal.replace("default", "deferred")))

    def test_literal_credentials_fire_env_references_do_not(self):
        literal = """\
publish_job:
  environment: extension-publish
  credentials:
    cws_refresh_token: ya29abcdef123456
"""
        hits = [f for f in findings_for(literal) if f.rule == "store-credentials-scoped"]
        self.assertEqual(len(hits), 1)
        self.assertIn("cws_refresh_token", hits[0].message)
        clean = """\
publish_job:
  environment: extension-publish
  credentials:
    cws_refresh_token: env/extension-publish/cws_refresh_token
"""
        self.assertNotIn("store-credentials-scoped", rules_hit(clean))

    def test_credential_keys_match_case_insensitive(self):
        spread = """\
publish_job:
  credentials:
    EDGE_API_KEY: ek_live_4402
    AMO_JWT_SECRET: f3j9value
"""
        hits = [f for f in findings_for(spread) if f.rule == "store-credentials-scoped"]
        self.assertEqual(len(hits), 2)


class VersionRuleTest(unittest.TestCase):
    def test_non_increasing_fires(self):
        findings = findings_for(
            'version: "1.9.2.15"\nprevious_version: "1.9.2.17"\n'
        )
        hits = [f for f in findings if f.rule == "extension-version-increases"]
        self.assertEqual(len(hits), 1)
        self.assertIn("1.9.2.15", hits[0].message)

    def test_part_bound_and_shape_fire(self):
        self.assertIn(
            "extension-version-increases",
            rules_hit('version: "1.9.2.70000"\nprevious_version: "1.9.2.5"\n'),
        )
        self.assertIn(
            "extension-version-increases",
            rules_hit('version: "1.9.2"\nprevious_version: "1.9.1"\n'),
        )
        self.assertIn(
            "extension-version-increases",
            rules_hit('version: 1.9\nprevious_version: 1.8\n'),
        )

    def test_increasing_four_part_is_silent(self):
        self.assertNotIn(
            "extension-version-increases",
            rules_hit('version: "1.9.2.17"\nprevious_version: "1.9.2.16"\n'),
        )

    def test_partial_documents_are_untouched(self):
        self.assertEqual(rules_hit('version: "1.9.2.17"\n'), set())


class ChannelRulesTest(unittest.TestCase):
    def test_shared_key_fires_distinct_keys_are_silent(self):
        shared = CHANNEL + "\n---\n" + CHANNEL.replace("canary", "stable")
        hits = [f for f in findings_for(shared) if f.rule == "channel-item-separation"]
        self.assertEqual(len(hits), 1)
        self.assertIn("shares its extension key", hits[0].message)
        distinct = CHANNEL + "\n---\n" + CHANNEL.replace(
            "canary", "stable"
        ).replace("MIIBojANBgkqhkiG9w0BAQEFAASC", "MIIBojANBgkqhkiG9w0BAQEFBASD")
        self.assertNotIn(
            "channel-item-separation", rules_hit(distinct))

    def test_channel_without_key_fires(self):
        findings = findings_for("channel: canary\n")
        self.assertTrue(
            any("declares no stable key" in f.message for f in findings if f.rule == "channel-item-separation")
        )

    def test_non_channel_docs_are_untouched(self):
        self.assertEqual(rules_hit(SUBMISSION), set())


class PermissionRegisterRulesTest(unittest.TestCase):
    SNAPSHOT = MANIFEST_SNAPSHOT + """\
  - tabs
host_permissions:
  - https://api.example.test/*
"""

    def test_uncovered_permissions_fire(self):
        findings = findings_for(self.SNAPSHOT + "\n---\n" + REGISTRY_ENTRY)
        hits = [
            f
            for f in findings
            if f.rule == "permission-justifications" and "no matching permission_register" in f.message
        ]
        rules = sorted(h.message.split("'")[1] for h in hits)
        self.assertEqual(
            rules,
            ["https://api.example.test/*", "tabs"],
        )
        self.assertTrue(any("'tabs'" in h.message for h in hits))

    def test_full_coverage_is_silent(self):
        snapshot = "name: Heimdall (canary)\npermissions:\n  - storage\n  - tabs\n"
        register = (
            "permission_register:\n"
            "  - permission: storage\n"
            "    justification: keeps preferences locally\n"
            "  - permission: tabs\n"
            "    justification: reads the active tab URL\n"
        )
        findings = findings_for(snapshot + "---\n" + register)
        register_hits = [f for f in findings if f.rule == "permission-justifications"]
        self.assertEqual(register_hits, [])

    def test_empty_justification_fires_at_the_register(self):
        findings = findings_for(
            "permission_register:\n  - permission: storage\n"
            "    justification: ''\n"
        )
        hits = [f for f in findings if f.rule == "permission-justifications"]
        self.assertEqual(len(hits), 1)
        self.assertIn("no justification text", hits[0].message)

    def test_plain_permission_list_without_name_is_untouched(self):
        self.assertEqual(rules_hit("permissions:\n  - storage\n"), set())


class KillSwitchRuleTest(unittest.TestCase):
    def test_missing_kill_switch_fires(self):
        findings = findings_for(
            "policy_keys:\n  - HeimdallHomepage\n  - TelemetryEnabled\n"
        )
        hits = [f for f in findings if f.rule == "kill-switch-declared"]
        self.assertEqual(len(hits), 1)
        self.assertIn("KillSwitch", hits[0].message)

    def test_kill_switch_present_is_silent(self):
        self.assertNotIn(
            "kill-switch-declared",
            rules_hit("policy_keys:\n  - KillSwitch\n  - TelemetryEnabled\n"),
        )


class BundleRulesTest(unittest.TestCase):
    REMOTE = """\
import { runAdapter } from "./adapter.js";

export function main(raw) {
  if (raw.dynamic) {
    eval(raw.expression);
  }
  const shell = document.createElement("div");
  shell.innerHTML = '<script src="https://cdn.partner.example/inject.js"></script>';
  return runAdapter(shell, raw);
}
"""

    def test_eval_and_remote_script_fire(self):
        findings = engine.scan_bundle(self.REMOTE, "bundle.js")
        hits = [f for f in findings if f.rule == "bundle-no-remote-code"]
        self.assertEqual(len(hits), 2)
        self.assertEqual(hits[0].line, self.REMOTE.split("\n").index("    eval(raw.expression);") + 1)

    def test_data_only_bundle_is_silent(self):
        clean = (
            'import { sendMessage } from "./protocol.js";\n'
            'export async function refresh(target) {\n'
            '  const response = await fetch("https://api.example.test/v1/selectors");\n'
            '  const payload = await response.json();\n'
            '  return sendMessage(target, { kind: "apply", payload });\n'
            '}\n'
        )
        rules = {f.rule for f in engine.scan_bundle(clean, "bundle.js")}
        self.assertEqual(rules, set())

    def test_source_map_pragma_and_map_files_fire(self):
        pragma = engine.scan_bundle(
            'export function main() {}\n//# sourceMappingURL=ext.bundle.js.map\n',
            "ext.bundle.js",
        )
        self.assertEqual([f.rule for f in pragma], ["bundle-no-source-maps"])

    def test_source_map_pragma_line(self):
        text = 'export function main() {}\n//# sourceMappingURL=ext.bundle.js.map\n'
        findings = engine.scan_bundle(text, "ext.bundle.js")
        self.assertEqual(findings[0].line, 2)


class UpdateFeedRulesTest(unittest.TestCase):
    FAILING = """\
<?xml version="1.0" encoding="UTF-8"?>
<gupdate xmlns="http://www.google.com/update2/response" protocol="2.0">
  <app appid="abcdefghijklmnopabcdefghijklmnop">
    <updatecheck codebase="http://updates.example.test/ext/heimdall-1.9.2.5.crx" version="1.9.2.5" />
  </app>
</gupdate>
"""
    PASSING = """\
<gupdate xmlns="http://www.google.com/update2/response" protocol="2.0">
  <app appid="abcdefghijklmnopabcdefghijklmnop">
    <updatecheck codebase="https://updates.example.test/ext/heimdall-1.9.2.5.crx" version="1.9.2.5" hash_sha256="7e2f3a9c" />
  </app>
</gupdate>
"""

    def test_http_and_missing_hash_fire(self):
        findings = engine.scan_update_manifest(self.FAILING, "updates.xml")
        hits = [f for f in findings if f.rule == "crx-update-feed-hardening"]
        self.assertEqual(len(hits), 2)
        self.assertIn("HTTPS", hits[0].message)
        self.assertEqual(hits[0].line, 4)

    def test_https_hashed_feed_is_silent(self):
        self.assertEqual(engine.scan_update_manifest(self.PASSING, "updates.xml"), [])


class FixtureMatrixTest(unittest.TestCase):
    """The selftest table must be green for every rule in the pack."""

    def test_selftest_table_green(self):
        lines, failures = engine.selftest(REPO_ROOT / "lints" / "fixtures")
        self.assertEqual(failures, [])
        self.assertEqual(len(lines), 2 + 2 * len(engine.RULES))

    def test_scan_path_dispatches_bundle_and_feed_files(self):
        findings = engine.scan_path(
            REPO_ROOT / "lints" / "fixtures" / "bundle-no-remote-code" / "failing"
        )
        self.assertTrue(any(f.rule == "bundle-no-remote-code" for f in findings))


class ExitCodeTest(unittest.TestCase):
    def test_main_selftest_exits_zero(self):
        self.assertEqual(engine.main(["--selftest"]), 0)

    def test_main_scan_with_findings_exits_nonzero(self):
        self.assertEqual(
            engine.main(
                [str(REPO_ROOT / "lints" / "fixtures" / "deferred-publish" / "failing")]
            ),
            1,
        )

    def test_main_scan_clean_fixture_exits_zero(self):
        self.assertEqual(
            engine.main(
                [str(REPO_ROOT / "lints" / "fixtures" / "deferred-publish" / "passing")]
            ),
            0,
        )

    def test_main_scan_clean_exits_zero(self):
        self.assertEqual(engine.main([]), 0)


class YamlParseTest(unittest.TestCase):
    def test_inline_map_seq_entries_parse_as_maps(self):
        value, _ = engine.parse_yaml("credentials:\n  - name: cws\n      \n  - name: edge\n")
        self.assertEqual(
            value,
            {"credentials": [{"name": "cws"}, {"name": "edge"}]},
        )

    def test_multi_doc_splitter(self):
        docs = list(engine._iter_yaml_docs("a: 1\n---\nb: 2\n"))
        self.assertEqual(len(docs), 2)
        self.assertEqual(docs[0][0], 1)
        self.assertEqual(docs[1][0], 3)

    def test_invalid_yaml_is_a_parse_finding(self):
        findings = findings_for("a: 1\n  b: 2\n")
        hit = [f for f in findings if f.rule == "yaml-parse"]
        self.assertTrue(hit)

    def test_unrelated_docs_are_untouched(self):
        self.assertEqual(
            rules_hit("release:\n  notes: approved\n"), set())


class EngineScanTextTest(unittest.TestCase):
    def test_engine_rules_table_is_complete(self):
        table, failures = engine.selftest(REPO_ROOT / "lints" / "fixtures")
        self.assertEqual(failures, [])
        for rule_id in BASELINE_RULES:
            self.assertTrue(any(rule_id in line.split()[0] for line in table[2:]))
    def test_rule_table_rendered(self):
        table, _ = engine.selftest(REPO_ROOT / "lints" / "fixtures")
        self.assertIn("rule", table[0])
        self.assertIn("section", table[0])


class ScanSurfaceTest(unittest.TestCase):
    """Directory scans read the contract surface (yaml, bundles, feeds)."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_mixed_tree_fires_on_contract_surface_only(self):
        self.write(
            "bad.yaml",
            SUBMISSION.replace("deferred", "default"),
        )
        self.write("NOTES.md", "The job used `publish: default` right here. { broken: [\n")
        self.write("run.sh", "#!/bin/sh\necho publishing\n")
        self.write("data.json", "{\"broken\": [}")
        self.write("hello.txt", "publish: default\n")
        findings = engine.scan_path(self.root)
        self.assertEqual([f.rule for f in findings], ["deferred-publish"])

    def test_listing_files_are_judged_on_names_only(self):
        self.write("store/chrome/en/description.md", "A listing edited ad hoc.\n")
        findings = engine.scan_path(self.root)
        rules = {f.rule for f in findings}
        self.assertEqual(rules, {"store-listing-code"})

    def test_single_non_policy_file_scan_is_empty(self):
        path = self.write("README.md", "no policy surface\n")
        self.assertEqual(engine.scan_path(path), [])

    def test_map_files_report_only_inside_scans(self):
        self.write("ext.bundle.js", "export function main() {}\n")
        self.write("ext.bundle.js.map", '{"version":3}')
        findings = engine.scan_path(self.root)
        hits = [f for f in findings if f.rule == "bundle-no-source-maps"]
        self.assertEqual(len(hits), 1)
        self.assertIn("ext.bundle.js.map", hits[0].message)


class LineAnchoringTest(unittest.TestCase):
    """Findings point at the offending element's line, not the doc start."""

    DOC = """\
store: cws
item: heimdall-canary
publish: default
token_note: see §8
"""

    def line_of(self, text, needle):
        for i, line in enumerate(text.split("\n"), 1):
            if needle in line:
                return i
        raise AssertionError("needle not found: %s" % needle)

    def test_publish_finding_points_at_publish_line(self):
        findings = engine.scan_text(self.DOC, "doc.yaml")
        hits = [f for f in findings if f.rule == "deferred-publish"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].line, self.line_of(self.DOC, "publish: default"))

    def test_credential_finding_points_at_the_value_line(self):
        doc = """\
publish_job:
  environment: extension-publish
  credentials:
    cws_refresh_token: ya29abcdef123456
"""
        findings = engine.scan_text(doc, "doc.yaml")
        hits = [f for f in findings if f.rule == "store-credentials-scoped"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].line, self.line_of(doc, "cws_refresh_token: ya29"))

    def test_version_finding_points_at_version_line(self):
        doc = 'version: "1.9.2.15"\nprevious_version: "1.9.2.17"\n'
        findings = engine.scan_text(doc, "doc.yaml")
        hit = [f for f in findings if f.rule == "extension-version-increases"][0]
        self.assertEqual(hit.line, self.line_of(doc, "version:"))

    def test_multi_document_lines_are_file_absolute(self):
        doc = """\
release:
  note: snapshot
---
store: cws
item: heimdall-canary
publish: default
"""
        hits = [f for f in engine.scan_text(doc, "multi.yaml") if f.rule == "deferred-publish"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].line, self.line_of(doc, "publish: default"))


class TreeCrossFileTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_register_in_another_file_covers_the_snapshot(self):
        (self.root / "manifest-snapshot.yaml").write_text(
            MANIFEST_SNAPSHOT + "\n  - tabs\n", encoding="utf-8"
        )
        (self.root / "permissions-register.yaml").write_text(
            """\
permission_register:
  - permission: storage
    justification: keeps preferences locally
  - permission: tabs
    justification: reads the active tab URL
""",
            encoding="utf-8",
        )
        rules = {f.rule for f in engine.scan_path(self.root)}
        self.assertNotIn("permission-justifications", rules)
        single = engine.scan_text(MANIFEST_SNAPSHOT + "\n  - tabs\n", "snapshot.yaml")
        self.assertIn("permission-justifications", {f.rule for f in single})

    def test_channel_key_shared_across_files_fires(self):
        (self.root / "canary.yaml").write_text(CHANNEL, encoding="utf-8")
        (self.root / "stable.yaml").write_text(
            CHANNEL.replace("canary", "stable"), encoding="utf-8"
        )
        findings = engine.scan_path(self.root)
        self.assertTrue(
            any(f.rule == "channel-item-separation" for f in findings)
        )


class AllowlistOverrideTest(unittest.TestCase):
    def test_override_is_gone_with_the_registry_concept(self):
        self.assertFalse(hasattr(engine, "DEVOPS_ALLOWED_REGISTRIES"))
        self.assertFalse(hasattr(engine, "scan_tf"))


if __name__ == "__main__":
    unittest.main()
