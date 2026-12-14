#!/usr/bin/env python3
"""The beautiful-devops-extension policy engine: a stdlib-only port of the
release checks that PLAYBOOK_DEVOPS_CHROME_EXTENSION.md makes blocking
(store delivery, channels, permissions, containment).

Each rule restates one requirement of the play, carries the section it comes
from, and is exercised by fixtures under lints/fixtures/<rule>/:

    lints/fixtures/<rule>/failing   must fire the rule (a finding with its id)
    lints/fixtures/<rule>/passing   must be silent for the rule

`python3 lints/engine.py --selftest` runs the matrix and prints the
rule-by-rule table; it exits non-zero when an expected rule does not fire.
The same scanner backs scripts/check-examples.py, which validates the YAML
example blocks in the docs. Every rule maps 1:1 to a play section and can be
ported to a CI gate (shell, JSON schema, or the stores' own lint tooling);
the Python harness is the gate that proves the rules fire.

Fixture surface, by kind:

- `*.yaml`/`*.yml` — release contract documents: manifest snapshots and
  permission registers (the CI-generated snapshots of §3), publish-job
  definitions (§4.2), channel inventories (§2), admin policy keys (§6.3).
- `*.js`/`*.mjs` — packaged bundle content: remote-code and source-map
  hygiene (§3, the play's rule 7).
- `*.xml` — self-hosted update manifests (§5, Appendix C).
- directories — store-listing completeness, judged on file names only (§7).

Stdlib only, Python 3.9+.
"""

from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

ENGINE_DIR = Path(__file__).resolve().parent
REPO_ROOT = ENGINE_DIR.parent


def _load_check_skill():
    """Import scripts/check-skill.py by path to reuse its YAML subset parser."""
    if _load_check_skill.module is not None:
        return _load_check_skill.module
    script = REPO_ROOT / "scripts" / "check-skill.py"
    spec = importlib.util.spec_from_file_location("check_skill", script)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load %s" % script)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    _load_check_skill.module = module
    return module


_load_check_skill.module = None


_ENTRY_RE = re.compile(r"^([^:{}\s\"'][^:]*?)\s*:(\s|$)")


def parse_yaml(text: str) -> Tuple[Any, Dict[Tuple[str, ...], int]]:
    """Parse one YAML document, tolerating inline map sequence entries.

    Release documents write lists like `permissions:` and `steps:` as
    `- key: value` items with sibling keys on deeper lines. The skill
    checker's subset parser reads those items as bare scalars, so the engine
    parses with a subclass whose sequence branch treats such an item as the
    first entry of a map and consumes the deeper sibling keys with it.
    """
    module = _load_check_skill()
    return _parser_class(module)(text).parse()


def _parser_class(module):
    YamlParser = module.YamlParser

    class Patched(YamlParser):
        def _parse_seq(self, indent, path):
            items: List[Any] = []
            index = 0
            while True:
                self._skip_empty()
                if self.i >= len(self.lines):
                    break
                line = self.lines[self.i]
                ind = self._indent(line)
                if ind < indent:
                    break
                if ind != indent:
                    raise module.YamlError(self.i + 1, "unexpected indent")
                content = line[ind:]
                if not (content.startswith("- ") or content == "-"):
                    break
                line_no = self.i + 1
                self.i += 1
                item_path = path + (str(index),)
                self.locs[item_path] = line_no
                rest = "" if content == "-" else content[2:].strip()
                if rest == "":
                    self._skip_empty()
                    if self.i < len(self.lines) and self._indent(self.lines[self.i]) > indent:
                        items.append(self._parse_value(self._indent(self.lines[self.i]), item_path))
                    else:
                        items.append(None)
                elif _ENTRY_RE.match(rest):
                    items.append(_parse_inline_map_item(self, rest, indent, item_path))
                else:
                    items.append(self._parse_scalar(rest, line_no))
                index += 1
            return items

    return Patched


def _parse_inline_map_item(parser, rest, seq_indent, path):
    """One sequence item `- key: value` plus its deeper sibling keys."""
    line_no = parser.i  # the sequence loop has already advanced past the line
    key, tail = parser._split_key(rest, line_no)
    result: Dict[str, Any] = {}
    parser.locs[path + (key,)] = line_no
    tail = tail.strip()

    def deeper_keys():
        # Comment (and blank) lines between sibling keys must not end the map:
        # skip them before peeking, or the remaining deeper keys never parse.
        parser._skip_empty()
        if parser.i < len(parser.lines) and not parser._is_empty(parser.lines[parser.i]):
            indent = parser._indent(parser.lines[parser.i])
            if indent > seq_indent:
                result.update(parser._parse_map(indent, path))
                return True
        return False

    if tail in ("|", "|-", "|+", ">", ">-", ">+"):
        result[key] = parser._parse_block(seq_indent, tail)
    elif tail:
        result[key] = parser._parse_scalar(tail, line_no)
        deeper_keys()
    else:
        parser._skip_empty()
        if parser.i < len(parser.lines) and not parser._is_empty(parser.lines[parser.i]) and parser._indent(parser.lines[parser.i]) > seq_indent:
            result[key] = parser._parse_value(parser._indent(parser.lines[parser.i]), path + (key,))
            deeper_keys()
        else:
            result[key] = None
    return result


@dataclass(frozen=True)
class Finding:
    rule: str          # the rule id this finding belongs to
    message: str       # what failed
    path: str          # the file the finding came from
    line: int          # 1-based line, 1 when not tied to a line


@dataclass
class Rule:
    """One play requirement the engine enforces."""

    id: str                      # stable rule id, e.g. "deferred-publish"
    section: str                 # the play section it restates
    summary: str                 # one line for the rule table


# ---------------------------------------------------------------------------
# Text scans: packaged bundles and update manifests
# ---------------------------------------------------------------------------

BUNDLE_SUFFIXES = (".js", ".mjs")
REMOTE_CODE_PATTERNS: Tuple[Tuple[str, str], ...] = (
    (r"\beval\s*\(", "eval( runs arbitrary code; stores reject remote code"),
    (r"\bnew\s+Function\s*\(", "new Function() is runtime code synthesis; remote code is rejected"),
    (
        r'\bimportScripts\s*\(\s*["\']https?://',
        "importScripts() pulls remote code into the service worker; bundle everything at build time",
    ),
    (
        r"""(?i)\bscript\.src\s*=\s*["']https?://""",
        "a <script> element is created from a remote URL; remote code is rejected, remote data only",
    ),
    (r"\<script[^>]+src\s*=\s*[\"']https?://", "a remote script URL appears in the packaged markup; remote code is rejected"),
    (r"""\bdynamic\s+import\s*\(\s*["']https?://""", "a dynamic import loads code from a remote URL; bundle everything at build time"),
)
SOURCEMAP_PATTERNS: Tuple[Tuple[str, str], ...] = (
    (r"//#\s*sourceMappingURL=", "the bundle carries a sourceMappingURL pragma; no source maps ship in the package"),
)
LISTING_REQUIRED_FILES = (
    "single_purpose.md",
    "permission_justifications.md",
    "privacy_practices.yaml",
)
LISTING_CONTENT_FILES = ("name.txt", "short_description.txt", "description.md")


def scan_bundle(text: str, rel: str) -> List[Finding]:
    """Remote-code and source-map hygiene over one packaged bundle (§3)."""
    findings: List[Finding] = []
    for pattern, message in REMOTE_CODE_PATTERNS:
        match = re.search(pattern, text, re.I)
        if match:
            line = text[: match.start()].count("\n") + 1
            findings.append(Finding("bundle-no-remote-code", message, rel, line))
    for pattern, message in SOURCEMAP_PATTERNS:
        match = re.search(pattern, text)
        if match:
            line = text[: match.start()].count("\n") + 1
            findings.append(Finding("bundle-no-source-maps", message, rel, line))
    return findings


def scan_dir_source_maps(paths: Sequence[Path]) -> List[Finding]:
    """No source maps and no map files in the packaged tree (§3, §14.2)."""
    findings: List[Finding] = []
    for path in sorted(paths):
        if path.suffix.lower() == ".map":
            findings.append(
                Finding(
                    "bundle-no-source-maps",
                    "the packaged tree carries a source-map file (%s); source maps go to the error tracker, not the ZIP"
                    % path.name,
                    path.as_posix(),
                    1,
                )
            )
    return findings


UPDATECHECK_RE = re.compile(r"<updatecheck\b[^>]*>", re.I)


def scan_update_manifest(text: str, rel: str) -> List[Finding]:
    """Self-hosted feeds serve HTTPS with a CRX hash (§5, Appendix C)."""
    findings: List[Finding] = []
    for match in UPDATECHECK_RE.finditer(text):
        element = match.group(0)
        line = text[: match.start()].count("\n") + 1
        codebase = re.search(r"""codebase\s*=\s*["']([^"']*)["']""", element)
        if codebase is None or not codebase.group(1).strip():
            findings.append(
                Finding("crx-update-feed-hardening", "the updatecheck element declares no codebase URL", rel, line)
            )
        elif not codebase.group(1).startswith("https://"):
            findings.append(
                Finding(
                    "crx-update-feed-hardening",
                    "the updatecheck codebase %r is not HTTPS; the CRX feed serves over HTTPS only" % codebase.group(1),
                    rel,
                    line,
                )
            )
        if 'hash_sha256' not in element:
            findings.append(
                Finding(
                    "crx-update-feed-hardening",
                    "the updatecheck element carries no hash_sha256; every served CRX ships its SHA-256",
                    rel,
                    line,
                )
            )
    return findings


# ---------------------------------------------------------------------------
# YAML contract documents
# ---------------------------------------------------------------------------

CREDENTIAL_KEY_RE = re.compile(
    r"(?i)(?:^|_)(?:token|tokens|password|passwd|secret|secrets|api[_-]?key|"
    r"private[_-]?key|refresh|credentials?)"
)


def _walk_credentials(mapping: Any) -> Iterator[Tuple[str, Any]]:
    """Yield (name, value) for secrets-named leaves of one mapping."""
    for name, value in mapping.items():
        if isinstance(value, dict):
            yield from _walk_credentials(value)
        elif CREDENTIAL_KEY_RE.search(str(name)):
            yield str(name), value


def _is_reference(value: Any) -> bool:
    """A value that points at an environment secret instead of holding one."""
    if not isinstance(value, str) or not value.strip():
        return True
    text = value.strip()
    if text.startswith("env/") or "${" in text or "secrets." in text:
        return True
    return False


def _store_credentials_scoped(rule_id: str, doc, locs, doc_start, rel: str, findings: List[Finding]) -> None:
    """§8 Store API credentials live only as environment secrets."""
    if not isinstance(doc, dict) or not isinstance(doc.get("publish_job"), dict):
        return
    for group in ("credentials", "env"):
        block = doc["publish_job"].get(group)
        if not isinstance(block, dict):
            continue
        for name, value in _walk_credentials(block):
            if not isinstance(value, (str, int, float)) and value is not None:
                continue
            if _is_reference(value):
                continue
            line = locs.get(("publish_job", group, name), 0)
            line = line + doc_start - 1 if line else doc_start
            findings.append(
                Finding(
                    rule_id,
                    "publish_job %s.%s holds a literal value; store API credentials are environment secrets (env/<name> or a secret reference)"
                    % (group, name),
                    rel,
                    line,
                )
            )


def _deferred_publish(rule_id: str, doc, locs, doc_start, rel: str, findings: List[Finding]) -> None:
    """§4.2 Store submissions publish deferred (go-live stays with us).

    Submissions appear either as top-level `store:`/`item:` documents or as
    `publish_job:` documents; the control is spelled `publish:` or
    `publish_type:` (the play uses both).
    """
    if not isinstance(doc, dict):
        return
    if "store" in doc and "item" in doc and isinstance(doc.get("store"), str) and isinstance(doc.get("item"), str):
        label = "%r/%r" % (doc.get("store"), doc.get("item"))
        publish = doc.get("publish", doc.get("publish_type"))
        path = ()
        source = doc
    elif isinstance(doc.get("publish_job"), dict):
        job = doc["publish_job"]
        label = "the publish job %r" % job.get("environment", "?")
        publish = job.get("publish", job.get("publish_type"))
        path = ("publish_job",)
        source = job
    else:
        return
    line = locs.get(path + ("publish",), 0) or locs.get(path + ("publish_type",), 0)
    line = line + doc_start - 1 if line else doc_start
    if not isinstance(publish, str) or publish.strip() not in ("deferred", "staged"):
        findings.append(
            Finding(
                rule_id,
                "store submission %s publishes with %r; deferred (or staged) publishing is required so go-live timing stays with the release"
                % (label, publish),
                rel,
                line,
            )
        )


def _version_parts(value: Any) -> Optional[Tuple[int, int, int, int]]:
    if not isinstance(value, str):
        return None
    parts = value.strip().split(".")
    if len(parts) != 4:
        return None
    try:
        numbers = tuple(int(part) for part in parts)
    except ValueError:
        return None
    if any(part < 0 or part > 65535 for part in numbers):
        return None
    return numbers  # type: ignore[return-value]


def _version_increases(rule_id: str, doc, locs, doc_start, rel: str, findings: List[Finding]) -> None:
    """§3, Appendix D: four-part versions, strictly increasing per item."""
    if not isinstance(doc, dict) or "version" not in doc or "previous_version" not in doc:
        return
    version = doc.get("version")
    previous = doc.get("previous_version")
    for field in ("version", "previous_version"):
        line = locs.get((field,), 0)
        line = line + doc_start - 1 if line else doc_start
        parts = _version_parts(doc.get(field))
        if parts is None:
            findings.append(
                Finding(
                    rule_id,
                    "%s %r is not a four-part version (MAJOR.MINOR.PATCH.BUILD, each ≤ 65535)" % (field, doc.get(field)),
                    rel,
                    line,
                )
            )
    version_parts, previous_parts = _version_parts(version), _version_parts(previous)
    if version_parts is None or previous_parts is None:
        return
    if version_parts <= previous_parts:
        line = locs.get(("version",), 0)
        line = line + doc_start - 1 if line else doc_start
        findings.append(
            Finding(
                rule_id,
                "version %s must be strictly higher than the previously uploaded %s; every upload increases the item's version"
                % (version, previous),
                rel,
                line,
            )
        )


def _kill_switch_declared(rule_id: str, doc, locs, doc_start, rel: str, findings: List[Finding]) -> None:
    """D9, §6.3: managed policy keys include the kill switch."""
    if not isinstance(doc, dict):
        return
    keys = doc.get("policy_keys")
    if not isinstance(keys, list):
        return
    names = {str(entry) for entry in keys}
    if "KillSwitch" not in names:
        line = locs.get(("policy_keys",), 0)
        line = line + doc_start - 1 if line else doc_start
        findings.append(
            Finding(
                rule_id,
                "the managed policy keys %s omit KillSwitch; the kill switch is the containment that does not wait for a store release"
                % ", ".join(sorted(names)) if names else "the managed policy declaration",
                rel,
                line,
            )
        )


DOCUMENT_CHECKS: List[Tuple[str, Callable[[str, Any, Any, int, str, List[Finding]], None]]] = [
    ("store-credentials-scoped", _store_credentials_scoped),
    ("deferred-publish", _deferred_publish),
    ("extension-version-increases", _version_increases),
    ("kill-switch-declared", _kill_switch_declared),
]


def _iter_yaml_docs(text: str) -> Iterator[Tuple[int, str]]:
    """Split a multi-document YAML file into (start line, body) pairs."""
    lines = text.splitlines()
    start: Optional[int] = None
    body: List[str] = []
    for number, line in enumerate(lines, 1):
        if re.fullmatch(r"---\s*", line) or re.fullmatch(r"\.\.\.\s*", line):
            if start is not None:
                yield start, "\n".join(body)
            start, body = None, []
            continue
        if start is None:
            if not line.strip():
                continue
            start = number
        body.append(line)
    if start is not None:
        yield start, "\n".join(body)


def _parse_yaml_doc(text: str) -> Tuple[Any, Dict[Tuple[str, ...], int]]:
    return parse_yaml(text)


def _yaml_docs(text: str, rel: str) -> Tuple[List[Tuple[str, int, Any, Dict[Tuple[str, ...], int]]], List[Finding]]:
    """Parse one file's YAML documents into (rel, start, value, locs) rows."""
    docs: List[Tuple[str, int, Any, Dict[Tuple[str, ...], int]]] = []
    parse_errors: List[Finding] = []
    for doc_start, body in _iter_yaml_docs(text):
        if not body.strip():
            continue
        try:
            value, locs = _parse_yaml_doc(body)
        except Exception as exc:
            parse_errors.append(
                Finding("yaml-parse", "YAML: %s" % (getattr(exc, "message", str(exc))), rel, doc_start)
            )
            continue
        docs.append((rel, doc_start, value, locs))
    return docs, parse_errors


def _check_docs(
    docs: Sequence[Tuple[str, int, Any, Dict[Tuple[str, ...], int]]],
) -> List[Finding]:
    findings: List[Finding] = []
    for rel, doc_start, doc, locs in docs:
        for rule_id, check in DOCUMENT_CHECKS:
            check(rule_id, doc, locs, doc_start, rel, findings)
    return findings


def _channel_item_separation(
    docs: Sequence[Tuple[str, int, Any, Dict[Tuple[str, ...], int]]],
) -> List[Finding]:
    """§2, rule 3: every channel is its own item — distinct IDs, keys, endpoints."""
    rule_id = "channel-item-separation"
    findings: List[Finding] = []
    keys: Dict[str, Tuple[str, str]] = {}
    for rel, doc_start, doc, locs in docs:
        if not isinstance(doc, dict):
            continue
        channel = doc.get("channel")
        if not isinstance(channel, str) or not channel.strip():
            continue
        line = locs.get(("channel",), 0)
        line = line + doc_start - 1 if line else doc_start
        key = doc.get("key")
        if not isinstance(key, str) or not key.strip():
            findings.append(
                Finding(rule_id, "channel %r declares no stable key of its own" % channel, rel, line)
            )
        else:
            previous = keys.get(key)
            if previous is not None and previous[0] != channel:
                findings.append(
                    Finding(
                        rule_id,
                        "channel %r shares its extension key with channel %r; separate IDs per channel, never a reused item"
                        % (channel, previous[0]),
                        rel,
                        line,
                    )
                )
            keys[key] = (channel, rel)
    return findings


def _is_manifest_snapshot(doc: Any) -> bool:
    return isinstance(doc, dict) and isinstance(doc.get("permissions"), list) and ("name" in doc or "manifest_snapshot" in doc)


def _permission_justifications(
    docs: Sequence[Tuple[str, int, Any, Dict[Tuple[str, ...], int]]],
) -> List[Finding]:
    """§7, rule 2: every declared permission or host pattern has a register entry."""
    rule_id = "permission-justifications"
    findings: List[Finding] = []
    register: Dict[str, Tuple[str, str]] = {}
    for rel, doc_start, doc, locs in docs:
        if not isinstance(doc, dict):
            continue
        entries = doc.get("permission_register")
        if isinstance(entries, list):
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                permission = entry.get("permission")
                if isinstance(permission, str) and permission.strip():
                    justification = entry.get("justification")
                    if not (isinstance(justification, str) and justification.strip()):
                        line = locs.get(("permission_register",), 0)
                        line = line + doc_start - 1 if line else doc_start
                        findings.append(
                            Finding(rule_id, "register entry %r carries no justification text" % permission, rel, line)
                        )
                    register[permission] = (rel, str(entry.get("justification") or ""))
    for rel, doc_start, doc, locs in docs:
        if not _is_manifest_snapshot(doc):
            continue
        declared: List[Tuple[str, str]] = [
            (str(permission), "permissions") for permission in doc.get("permissions") or [] if isinstance(permission, str)
        ]
        host = doc.get("host_permissions")
        if isinstance(host, list):
            declared.extend((str(pattern), "host_permissions") for pattern in host if isinstance(pattern, str))
        for permission, source in declared:
            if permission not in register:
                line = locs.get(("permissions",), 0)
                line = line + doc_start - 1 if line else doc_start
                findings.append(
                    Finding(
                        rule_id,
                        "manifest snapshot declares %s entry %r but the scanned tree has no matching permission_register justification"
                        % (source, permission),
                        rel,
                        line,
                    )
                )
    return findings


def _store_listing_code(paths: Sequence[Path]) -> List[Finding]:
    """§7, D8: listing, privacy and justifications are reviewed code.

    Any directory that carries listing content must carry the full reviewed
    set: the single-purpose statement, the permission justifications, and the
    privacy practices answers.
    """
    rule_id = "store-listing-code"
    findings: List[Finding] = []
    directories: Dict[Path, List[Path]] = {}
    for path in sorted(paths):
        directories.setdefault(path.parent, []).append(path)
    for directory, members in sorted(directories.items()):
        names = {member.name for member in members}
        if not any(name in names for name in LISTING_CONTENT_FILES):
            continue
        label = "%s:%s" % (directory.name or ".", ", ".join(sorted(n for n in names if n in LISTING_CONTENT_FILES)))
        for required in LISTING_REQUIRED_FILES:
            if required not in names:
                findings.append(
                    Finding(
                        rule_id,
                        "store listing %s is edited without %s; listing, justifications and privacy answers are reviewed code"
                        % (label, required),
                        (directory / required).as_posix(),
                        1,
                    )
                )
    return findings


def scan_text(text: str, rel: str) -> List[Finding]:
    """Scan YAML text (one fixture file or one example block)."""
    docs, findings = _yaml_docs(text, rel)
    findings.extend(_check_docs(docs))
    findings.extend(_channel_item_separation(docs))
    findings.extend(_permission_justifications(docs))
    return findings


def _policy_file(path: Path) -> bool:
    return path.suffix in (".yaml", ".yml", ".js", ".mjs", ".xml")


def _listing_file(path: Path) -> bool:
    """Files whose bare name carries listing surface (content never read)."""
    return path.name in (set(LISTING_CONTENT_FILES) | set(LISTING_REQUIRED_FILES))


def scan_paths(paths: Sequence[Path], rel_label: str = "scan") -> List[Finding]:
    """Scan one tree: document rules, tree rules, bundle and feed rules.

    Contract documents (.yaml), packaged bundles (.js/.mjs) and update
    manifests (.xml) are read; listing files are judged on their names in the
    directory layout, never on content.
    """
    docs: List[Tuple[str, int, Any, Dict[Tuple[str, ...], int]]] = []
    findings: List[Finding] = []
    read_paths: List[Path] = []
    map_files: List[Path] = []
    for path in sorted(paths):
        if not path.is_file():
            continue
        if path.suffix in (".yaml", ".yml"):
            rel = "%s/%s" % (rel_label, path.name)
            text = path.read_text(encoding="utf-8")
            file_docs, parse_errors = _yaml_docs(text, rel)
            docs.extend(file_docs)
            findings.extend(parse_errors)
            read_paths.append(path)
        elif path.suffix in BUNDLE_SUFFIXES:
            rel = "%s/%s" % (rel_label, path.name)
            findings.extend(scan_bundle(path.read_text(encoding="utf-8"), rel))
        elif path.suffix == ".xml":
            rel = "%s/%s" % (rel_label, path.name)
            findings.extend(scan_update_manifest(path.read_text(encoding="utf-8"), rel))
        elif path.suffix.lower() == ".map":
            map_files.append(path)
        elif _listing_file(path):
            read_paths.append(path)
    findings.extend(_check_docs(docs))
    findings.extend(_channel_item_separation(docs))
    findings.extend(_permission_justifications(docs))
    findings.extend(scan_dir_source_maps(map_files))
    findings.extend(_store_listing_code(read_paths + [p for p in paths if p.is_file() and _listing_file(p)]))
    return findings


def scan_path(path: Path, rel_label: str = "scan") -> List[Finding]:
    """Scan a file or directory. Directories read the contract surface."""
    if path.is_dir():
        return scan_paths(sorted(path.rglob("*")), rel_label)
    return scan_paths([path], rel_label)


RULES = [
    Rule(
        id="bundle-no-remote-code",
        section="DEVOPS_CHROME_EXTENSION §3, preamble rule 7",
        summary="packaged bundles carry no eval/new Function, remote script URLs, or runtime code synthesis",
    ),
    Rule(
        id="bundle-no-source-maps",
        section="DEVOPS_CHROME_EXTENSION §3, §14.2",
        summary="the packaged tree ships no source maps; they go to the error tracker with the release",
    ),
    Rule(
        id="channel-item-separation",
        section="DEVOPS_CHROME_EXTENSION §2, preamble rule 3",
        summary="every channel is its own store item with a distinct key and baked API endpoint",
    ),
    Rule(
        id="extension-version-increases",
        section="DEVOPS_CHROME_EXTENSION §3, §4.2, Appendix D",
        summary="four-part versions, strictly increasing over any previously uploaded version",
    ),
    Rule(
        id="permission-justifications",
        section="DEVOPS_CHROME_EXTENSION §7, Appendix B, preamble rule 2",
        summary="every declared permission or host pattern carries a register justification",
    ),
    Rule(
        id="deferred-publish",
        section="DEVOPS_CHROME_EXTENSION §4.2, D7, §11",
        summary="store submissions publish deferred (or staged), keeping go-live with the release",
    ),
    Rule(
        id="store-credentials-scoped",
        section="DEVOPS_CHROME_EXTENSION §8, preamble rule 5",
        summary="store API credentials are environment secrets, never literal values in a publish job",
    ),
    Rule(
        id="crx-update-feed-hardening",
        section="DEVOPS_CHROME_EXTENSION §5, Appendix C",
        summary="self-hosted update manifests serve HTTPS codebases with a SHA-256 hash of the CRX",
    ),
    Rule(
        id="store-listing-code",
        section="DEVOPS_CHROME_EXTENSION §7, D8, preamble rule 6",
        summary="a store listing ships with its single purpose, permission justifications and privacy practices",
    ),
    Rule(
        id="kill-switch-declared",
        section="DEVOPS_CHROME_EXTENSION §6.3, D9",
        summary="the managed policy keys include the KillSwitch containment switch",
    ),
]

RULE_BY_ID: Dict[str, Rule] = {rule.id: rule for rule in RULES}


def _fixture_rel(label: str, path: Path) -> str:
    try:
        return path.resolve().relative_to(REPO_ROOT.resolve()).as_posix()
    except ValueError:
        return "%s/%s" % (label, path.name)


def selftest(fixtures_root: Path) -> Tuple[List[str], List[str]]:
    """Run the fixture matrix. Return (table lines, failure messages)."""
    rows: List[Dict[str, str]] = []
    failures: List[str] = []
    for rule in RULES:
        for label, must_fire in (("failing", True), ("passing", False)):
            directory = fixtures_root / rule.id / label
            if not directory.is_dir():
                rows.append({"rule": rule.id, "section": rule.section, "fixture": label, "status": "MISSING"})
                failures.append("%s/%s: fixtures missing" % (rule.id, label))
                continue
            findings = scan_path(directory, rule.id)
            bad = [f for f in findings if f.rule == "yaml-parse"]
            for f in bad:
                failures.append("%s/%s: %s" % (rule.id, label, format_finding(f)))
            hit = any(f.rule == rule.id for f in findings)
            if must_fire and not hit:
                rows.append({"rule": rule.id, "section": rule.section, "fixture": label, "status": "MISSING"})
                failures.append("%s/%s: rule did not fire" % (rule.id, label))
            elif not must_fire and hit:
                rows.append({"rule": rule.id, "section": rule.section, "fixture": label, "status": "FIRED ON PASSING"})
                failures.append("%s/%s: rule fired on the passing fixture" % (rule.id, label))
            else:
                rows.append({"rule": rule.id, "section": rule.section, "fixture": label, "status": "ok"})
    w_rule = max([10] + [len(r["rule"]) for r in rows])
    w_section = max([7] + [len(r["section"]) for r in rows])
    w_fixture = max([7] + [len(r["fixture"]) for r in rows])
    lines = [
        "%s  %s  %s  status" % ("rule".ljust(w_rule), "section".ljust(w_section), "fixture".ljust(w_fixture)),
        "%s  %s  %s  ------" % ("-" * w_rule, "-" * w_section, "-" * w_fixture),
    ]
    lines.extend(
        "%s  %s  %s  %s" % (r["rule"].ljust(w_rule), r["section"].ljust(w_section), r["fixture"].ljust(w_fixture), r["status"])
        for r in rows
    )
    return lines, failures


def format_finding(f: Finding) -> str:
    return "%s:%d: [%s] %s" % (f.path, f.line or 1, f.rule, f.message)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="beautiful-devops-extension policy engine")
    parser.add_argument("paths", nargs="*", type=Path, help="files or directories to scan")
    parser.add_argument("--selftest", action="store_true", help="run the fixture matrix")
    args = parser.parse_args(argv)
    if args.selftest:
        lines, failures = selftest(REPO_ROOT / "lints" / "fixtures")
        sys.stdout.write("\n".join(lines) + "\n")
        if failures:
            for failure in failures:
                sys.stderr.write("check-lints: %s\n" % failure)
            return 1
        sys.stdout.write("\n%d rules fire on failing and stay silent on passing\n" % len(RULES))
        return 0
    findings: List[Finding] = []
    files: List[Path] = []
    for path in args.paths:
        if path.is_dir():
            files.extend(sorted(p for p in path.rglob("*") if p.is_file()))
        else:
            files.append(path)
    for path in files:
        findings.extend(scan_path(path))
    for f in findings:
        sys.stdout.write(format_finding(f) + "\n")
    sys.stdout.write("\n%d findings across %d files\n" % (len(findings), len(files)))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
