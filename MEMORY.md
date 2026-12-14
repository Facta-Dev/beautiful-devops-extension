# MEMORY.md — beautiful-devops-extension

Durable operational memory for this repo: decisions, constraints and
pointers. One fact per line under the right heading; no transcripts, no
secrets.

## Protocol

This repo follows the memory-ops rule (`.claude/rules/memory-ops.md`):
for structural questions consult the indexes before grep/read — CodeGraph
(`.codegraph/`, `codegraph explore "<question>"`) and Graphify
(`graphify-out/graph.json`, `graphify query "<question>"`). The
knowledge-sync hook keeps both fresh after edits.

## Decisions

- Skills pack, not a release pipeline product: three published skills
  teach and enforce the browser-extension delivery contract; no extension
  source tree, no `mcp.json`, and no store credentials ship here.
- Source of truth is the playbook repo, not this repo:
  `PLAYBOOK_DEVOPS_CHROME_EXTENSION.md` (reviewed 2026-11-19, depends on
  MASTER, DEVOPS_INFRA, CHROME_EXTENSION, SECURITY, TESTS, AUDIT); skill
  sections cite play sections, and dated claims carry the play's `(verify)`
  marks. A verbatim copy of the play ships in `playbooks/`.
- The policy pack is stdlib Python on purpose: no conftest/opa/kyverno/
  terraform binaries in CI; each rule maps 1:1 to a play section and is
  designed to port to a CI gate (shell, JSON schema, or a store lint),
  with the harness as the gate that proves the rules fire. The scanner
  reads `.yaml`/`.yml` contract documents, `.js`/`.mjs` bundles and
  `.xml` update manifests, and judges store listings by directory layout.
- The YAML-subset parser in `scripts/check-skill.py` is reused by the
  engine via a patched sequence branch (`lints/engine.py`), so release
  documents' list items like `- permission: storage` parse as maps.

## Constraints

- SKILL.md bodies stay under 500 lines; longer material goes to
  `references/` digests (5–10 KB each), all linked from the skill.
- Every rule in `lints/engine.py` keeps a failing fixture that fires and a
  passing fixture that stays silent; `scripts/check-lints.sh` fails on any
  gap.
- YAML blocks in README, CONTRIBUTING, `examples/`, and the skills must
  pass the policy engine (or carry a skip reason in
  `scripts/examples.json`; `first_line` pins block order).
- Four gates green before push: `check-skill.py`, `check-examples.py`,
  `check-lints.sh`, `python3 -I -m unittest discover -s tests -t .`.

## Pointers

- Playbooks: `playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md` (verbatim)
  plus `ai-coding-playbook/PLAYBOOK_MASTER.md`, `PLAYBOOK_CHROME_EXTENSION.md`,
  `PLAYBOOK_DEVOPS_INFRA.md`, `PLAYBOOK_SECURITY.md`, `PLAYBOOK_TESTS.md`,
  `PLAYBOOK_AUDIT.md`.
- Sibling with the shared plane and manifest shape: `work/beautiful-devops`
  (platform/infra pack); `work/beautiful-devops-frontend` (frontend pack).
- Eval layout: `case.yaml` (`schema_version`, `name`, `expected_outcome`),
  `prompt.md` (tags/max_turns/timeout_seconds), `graders/NN-slug.md`
  (type/focus/weight), `files/` + `place-files.sh`.
