<p align="center">
  <img src="assets/icon.png" alt="Beautiful DevOps Extension: a hexagon-cluster glyph with three wired nodes" width="160">
</p>

# Beautiful DevOps Extension

Three standard [Agent Skills](https://agentskills.io) and a policy pack that
teach coding agents to build, review, and port **browser-extension
release pipelines** — Chrome Web Store, Edge Add-ons and Firefox AMO
delivery, enterprise channels through private listings or a self-hosted
CRX update feed, staged rollout and containment:

- **`devops-extension-best-practices`** loads whenever an agent adds a
  channel manifest, a publish job, a store listing, a permission
  justification, an update-feed manifest, or rollout gates, and steers it
  toward one store item per channel, four-part tag-driven versions, the
  deterministic ZIP, approval-gated deferred publishing, listings and
  privacy answers as code, and a rehearsed kill switch.
- **`devops-extension-review`** reviews a publish job, a channel inventory,
  a listing tree, an update feed, a packaged bundle, or a diff — and
  writes a prioritized report where every finding cites the play rule it
  breaks and shows the fix. Remote code and credential exposure rank above
  everything.
- **`devops-extension-port`** moves a hand-run release pipeline onto the
  as-code contract — dashboard publishing into approval-gated CI with
  deferred publishing, one shared extension ID into per-channel items,
  hand-pasted versions into tag-driven versioning, dashboard listing edits
  into listing-as-code, silence into governed telemetry and rehearsed
  containment — porting evidence first and writing a `PORTING.md`.
- **`lints/`** is a policy pack: ten stdlib-Python rules with failing and
  passing fixtures, a harness that proves every rule fires, and bundle,
  feed and YAML checkers that gate the examples in this repo.

They work with Claude Code, OpenAI Codex, GitHub Copilot, Cursor, Gemini
CLI, and any other agent that reads the Agent Skills format. The three
skills teach and enforce the release contract; they are not the product
itself — no extension source tree, no store credentials, and no MCP server
ships in this repository.

### Changelog

Every change to this repository is recorded in [CHANGELOG.md](CHANGELOG.md) —
Keep a Changelog format, dated entries, newest first (see CLAUDE.md for the
convention). Latest, in one line: the multi-part eval graders were split into
one-assertion-per-file graders the judge grades individually, the checker
skips committed eval-results archives, and a `channel-listing-optimizer`
agent joined the kit — a Facta-Dev customization of the ei2 SEO/GEO listing
methodology (see [CREDITS.md](CREDITS.md)). Evaluated 2026-12-14: all three
eval cases score positive deltas (+0.87 / +0.81 / +0.58).

## The playbooks

These skills are the runnable, machine-checked enforcement of the
[facta playbooks](https://github.com/Facta-Dev/ai-coding-playbook). Start
with [`PLAYBOOK_MASTER.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_MASTER.md)
— the catalog, precedence and cross-playbook invariants — then read
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
for this layer (a verbatim copy ships in
[`playbooks/`](playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)), and use
this repository as the worked example. The extension's design rules come
from [`PLAYBOOK_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_CHROME_EXTENSION.md),
the delivery base it specializes from
[`PLAYBOOK_DEVOPS_INFRA.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_INFRA.md);
the shared contracts (`PLAYBOOK_SECURITY.md`, `PLAYBOOK_TESTS.md`,
`PLAYBOOK_URLS.md`, `PLAYBOOK_AUDIT.md`, `PLAYBOOK_CLAUDE_CODE.md`) apply
across the series.

This repository is one of the **twenty-one** implementations of the single
playbook set (the **1:n** series: `ai-coding-playbook` is the 1, the
Beautiful repositories are the n). It implements
`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`; the playbook governs this
repository, and implementation gaps are reported upstream. The rule is in
[`PLAYBOOK_MASTER_PART3.md` §12](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_MASTER_PART3.md).

## What the skills cover

Every rule in the skills is distilled from the play, and each section
cites the play section it restates:

- **Channels are separate extensions.** One store item per channel with
  its own committed `key`, listing and endpoint; telemetry tagged with
  `channel` and `version` (§2, D4).
- **Permissions are the release risk.** The permission diff gate, the
  register with a justification per permission or host pattern, the
  announce-a-release-ahead procedure, never bundling with urgent fixes
  (§4.1, §6.4, Appendix B).
- **The same reviewed bytes go everywhere.** The deterministic ZIP, the
  bundle scan (no remote code, no source maps), the hash-equality check,
  version monotonicity (`MAJOR.MINOR.PATCH.BUILD`, tag-driven), and
  provenance/SBOM attachments (§3, §4.2, Appendix D).
- **Store accounts are crown jewels.** Group publishers, hardware-backed
  2-step verification, minimum roles, API credentials only as environment
  secrets in protected CI environments, the CRX key in HSM (§8, D10).
- **Listings, privacy answers and justifications are code.** The
  `store/` tree with privacy/security CODEOWNERS and CI consistency
  checks against actual behavior (§7, D8).
- **Stores can't roll back.** Deferred publishing keeps go-live with the
  release; the rollback is a higher version with the revert; immediate
  containment is the managed-policy kill switch plus signed remote
  config; staged rollout with health gates where missing telemetry halts
  promotion (§4.2, §6, D7, D9).
- **Enterprise distribution done right.** Private listings for
  admin force-install, `ExtensionSettings` guidance, self-hosted feeds
  with HTTPS, `hash_sha256` and downgrade protection (§5, Appendix C).
- **Humans submit and approve.** Agents prepare diffs, justifications and
  checklists via PRs; approvals, store roles and credentials stay human
  (§4.2, §12).

The `(verify)`-marked claims (store APIs, rollout controls, review
timelines, the 2SV requirement) are store behavior: pin and re-verify at
adoption, not memorized.

## The policy pack

The skills teach the rules; the engine proves they fire.
[`lints/engine.py`](lints/engine.py) is stdlib Python 3.9+ operating on
release-contract documents, packaged bundles and update manifests — no
conftest, opa, kyverno, or terraform binary is needed. Every rule maps 1:1
to a play section and can be ported to a CI gate (shell, JSON schema, or a
store lint); the Python harness is the gate that proves each rule actually
fires.

| Rule | Fires on | Passing fixture | Play |
|---|---|---|---|
| `bundle-no-remote-code` | `eval(`, `new Function`, remote script URLs in packaged `.js` | data-only `fetch()` bundle | §3, preamble rule 7 |
| `bundle-no-source-maps` | `sourceMappingURL=` pragmas and `.map` files in the package | clean bundle | §3, §14.2 |
| `channel-item-separation` | two channels sharing one extension `key` | distinct committed keys | §2, preamble rule 3 |
| `extension-version-increases` | non-4-part or non-increasing versions | strictly higher 4-part version | §3, §4.2, Appendix D |
| `permission-justifications` | declared permissions with no register entry | justified register covering all | §7, Appendix B |
| `deferred-publish` | `publish: default` (or missing) on a store submission | `publish: deferred` / `staged` | §4.2, D7, §11 |
| `store-credentials-scoped` | literal store API credentials in a publish job | `env/…` secret references | §8, preamble rule 5 |
| `crx-update-feed-hardening` | `http://` codebases, missing `hash_sha256` | HTTPS + hashed `updatecheck` | §5, Appendix C |
| `store-listing-code` | a listing directory missing its single-purpose, justification or privacy files | complete `store/…/en/` tree | §7, D8 |
| `kill-switch-declared` | managed policy keys without `KillSwitch` | the switch present | §6.3, D9 |

The engine's findings carry element-anchored line numbers (the
`eval(`, the credential key, the `<updatecheck`, or the `version:` line)
and its tree-level rules (channel separation, permission coverage, listing
completeness) evaluate across every file of a directory scan: the channel
document in one file and the register in another satisfy the rule.
Directory scans read only the contract surface — `.yaml`/`.yml` release
documents, `.js`/`.mjs` bundles, `.xml` update manifests — and name-only
listing assessment; markdown, shell scripts, and packaged state such as
`.map` fixtures are judged where the rule names them.

Prove them from the repo root:

```bash
bash scripts/check-lints.sh
```

It exits non-zero if a rule stops firing on its failing fixture or fires
on its passing fixture, and prints the rule-by-rule table above. The same
engine backs `scripts/check-examples.py`, which validates every YAML block
in the README, CONTRIBUTING, `examples/`, and the skills.

```bash
python3 scripts/check-examples.py
python3 scripts/check-skill.py
python3 -I -m unittest discover -s tests -t .
```

## Agent kit (Claude Code)

This repo carries the platform kit plane from
[`ai-coding-playbook`](https://github.com/Facta-Dev/ai-coding-playbook):
`.claude/agents`, `.claude/skills`, `.claude/commands`, and the
`model-routing:ollama` block in `CLAUDE.md`. The
`channel-listing-optimizer` agent optimizes one channel's store listing
for store search and AI answer engines against the listing-as-code
contract (§7, D8). Some agents in this pack are Facta-Dev customizations
of ei2 methodology agents (https://facta.dev/products/ei2), used under
their MIT license — the provenance and what changed are in
[CREDITS.md](CREDITS.md).

Verify or repair the wiring from the playbook checkout:

```
bash ai-coding-playbook/scripts/claude-kit/configure-repo.sh . --check
```

`configure-repo.sh` is idempotent, never deletes, and backs up
`.claude/settings.json` under `.claude/backups/` before any merge.

## Toolchain

The repository is built and maintained with the same code-intelligence and
token stack as the Beautiful series, installed and wired by
[`ai-coding-playbook`](https://github.com/Facta-Dev/ai-coding-playbook):

| Tool | Role in this repository |
| --- | --- |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Builds the queryable knowledge graph at `graphify-out/graph.json`; `/graphify` and `graphify query` answer cross-file questions. |
| [CodeGraph](https://github.com/colbymchenry/codegraph) | Indexes symbols into `.codegraph/`; `codegraph explore`, `impact` and `affected` answer structural questions before grep. |
| [RTK](https://github.com/rtk-ai/rtk) | Token-optimized shell proxy: a `PreToolUse` hook rewrites commands and `rtk gain` reports the savings. |
| [Open Code Review](https://github.com/Facta-Dev/open-code-review) | Runs the deterministic review pre-pass: `ocr delegate` selects the reviewable files and rules, and `ocr review` adds line-level findings with a per-run model tier. |
| [claudectx](https://github.com/Horilla/claudectx) | Audits what the context loads and what it costs; `npx claudectx analyze` is read-only. |
| [Codebase Memory MCP](https://github.com/DeusData/codebase-memory-mcp) | Optional second code graph over MCP, with the startup timeouts its large binary needs. |
| [Understand Anything](https://github.com/Egonex-AI/Understand-Anything) | Codebase-comprehension plugin: layers, guided tours and the knowledge-graph dashboard. |
| [claude-code-cli-cost-tracker](https://github.com/Facta-Dev/claude-code-cli-cost-tracker) | Stop-hook accounting: per-model token totals, with USD, land in `.claude/costs.json`. |

`scripts/hooks/knowledge-sync.sh` runs `codegraph sync` and `graphify
update` after an edit and when a response ends; `scripts/hooks/cost-sync.sh`
bills the session. The `memory-ops` rule in `.claude/rules/memory-ops.md`
makes the order explicit: CodeGraph and Graphify before grep, the
repository `MEMORY.md` before re-deriving history. The indexes and the
cost file are local to the checkout and gitignored; nothing here is
imported by the product build.

Install reference and the verified versions:
[`PLAYBOOK_INSTALL.md` §4.2](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_INSTALL.md#42-code-intelligence-and-token-tools)
and the [playbook README §4.4](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/README.md#44-the-ai-toolchain).

## Install

Each skill is a folder under `skills/`:
`devops-extension-best-practices/`, `devops-extension-review/`, and
`devops-extension-port/`. Every option below puts those folders where your
agent looks for skills. Install all three; the review and port skills lean
on the best-practices skill for the contract.

### Any agent, one command

The [`skills`](https://github.com/vercel-labs/skills) installer supports
most agents (Node 22.20 or later):

```bash
npx skills add Facta-Dev/beautiful-devops-extension
```

Add `-g` to install for your user instead of the current project, or
`-a <agent>` to pick an agent, such as `-a codex` or `-a cursor`.

### Claude Code

Install it as a plugin so updates arrive with one command:

```bash
claude plugin install beautiful-devops-extension --marketplace Facta-Dev/beautiful-devops-extension
```

Inside a session, the same thing is:

```
/plugin marketplace add Facta-Dev/beautiful-devops-extension
/plugin install beautiful-devops-extension@beautiful-devops-extension
```

This installs all three skills. They appear as
`/beautiful-devops-extension:devops-extension-best-practices`,
`/beautiful-devops-extension:devops-extension-review`, and
`/beautiful-devops-extension:devops-extension-port`, though you rarely
need to call them, since they trigger on their own. To try it for one
session without installing, clone the repo and run
`claude --plugin-dir ./beautiful-devops-extension`.

### OpenAI Codex

Install it as a plugin:

```bash
codex plugin marketplace add Facta-Dev/beautiful-devops-extension
codex plugin add beautiful-devops-extension@beautiful-devops-extension
```

This installs all three skills as
`beautiful-devops-extension:devops-extension-best-practices`,
`beautiful-devops-extension:devops-extension-review`, and
`beautiful-devops-extension:devops-extension-port`. The same package works
in the ChatGPT desktop app.

### GitHub Copilot

With GitHub CLI 2.90 or later:

```bash
gh skill install Facta-Dev/beautiful-devops-extension devops-extension-best-practices
gh skill install Facta-Dev/beautiful-devops-extension devops-extension-review
gh skill install Facta-Dev/beautiful-devops-extension devops-extension-port
```

This installs into the current project by default. Add `--scope user` to
install for your user, or `--agent <name>` to install for a different
agent.

### Gemini CLI

```bash
gemini skills install https://github.com/Facta-Dev/beautiful-devops-extension --path skills/devops-extension-best-practices
gemini skills install https://github.com/Facta-Dev/beautiful-devops-extension --path skills/devops-extension-review
gemini skills install https://github.com/Facta-Dev/beautiful-devops-extension --path skills/devops-extension-port
```

### Cursor or anything else: copy the folder

Clone the repo and copy the three skill folders into your agent's skills
directory. Most agents now read the shared `.agents/skills/` location:

```bash
git clone https://github.com/Facta-Dev/beautiful-devops-extension
mkdir -p ~/.agents/skills
cp -R beautiful-devops-extension/skills/devops-extension-* ~/.agents/skills/
```

| Agent | User directory | Project directory |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| GitHub Copilot | `~/.copilot/skills/` or `~/.agents/skills/` | `.github/skills/` or `.agents/skills/` |
| Cursor | `~/.cursor/skills/` or `~/.agents/skills/` | `.cursor/skills/` or `.agents/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.agents/skills/` |

Claude Code does not read `.agents/skills/`, so use its own directory or
the plugin. Restart the agent if the skill doesn't show up right away.

### claude.ai

claude.ai takes one zip per skill, with the skill folder as the zip root:

```bash
cd skills
zip -r ../devops-extension-best-practices.zip devops-extension-best-practices -x '*.DS_Store' -x '*/evals/*'
zip -r ../devops-extension-review.zip devops-extension-review -x '*.DS_Store' -x '*/evals/*'
zip -r ../devops-extension-port.zip devops-extension-port -x '*.DS_Store' -x '*/evals/*'
```

Upload each under **Customize > Skills**. Code execution must be enabled
first.

## Reviewing a release setup

Ask your agent to review a publish job, a channel inventory, a listing
tree, an update feed, or a diff — for example "review this release setup"
or "is this release process ready for the next upload?". The
`devops-extension-review` skill ranks remote-code and credential findings
above style, cites `file:line` and the play section for every finding,
shows each fix as a small change, and ends with what the setup already
does well. [`examples/review-extension.md`](examples/review-extension.md)
is a full worked review of a plausible flawed release setup, marked as an
example.

## Layout

```
beautiful-devops-extension/
├── .claude-plugin/
│   ├── plugin.json         Claude Code plugin manifest
│   └── marketplace.json    lets this repo act as its own marketplace
├── .agents/plugins/
│   └── marketplace.json    the same, for Codex
├── plugin.json             Codex and ChatGPT plugin manifest
├── assets/icon.png         plugin icon for Codex and ChatGPT
├── skills/
│   ├── devops-extension-best-practices/  writing skill, with play digests in references/
│   ├── devops-extension-review/          review skill
│   └── devops-extension-port/            porting skill
├── playbooks/
│   └── PLAYBOOK_DEVOPS_CHROME_EXTENSION.md  verbatim copy of the governing play
├── lints/
│   ├── engine.py             the stdlib policy engine (rules + selftest)
│   └── fixtures/             one failing and one passing fixture per rule
├── scripts/
│   ├── check-skill.py        validates skills, evals, and manifests
│   ├── check-lints.sh        proves every rule in the pack fires
│   ├── check-examples.py     validates every YAML example in the docs
│   ├── examples.json         ledger for fragment and quoted blocks
│   ├── package-openai-plugin.py   builds the ChatGPT / Codex directory ZIP
│   └── hooks/                Claude Code kit hooks (cost sync, guard, graph sync)
├── examples/
│   └── review-extension.md   a full worked review of a flawed release setup
├── tests/                    the gates, tested
├── CHANGELOG.md
├── CONTRIBUTING.md
├── PRIVACY.md
└── README.md
```

## Testing the skills

`skills/*/evals/` holds one test case per skill in the layout
`claude plugin eval` reads: a baseline task on a flawed release contract
(`devops-extension-best-practices`), a review of a flawed release setup
(`devops-extension-review`), and a port of a laptop-published extension
pipeline into the contract (`devops-extension-port`). Each case has the
prompt, a description of a good result, and one assertion per file under
`graders/`. Run a case with and without the skill from the skill's
directory:

```bash
claude plugin eval . --allow-tools Write,Edit,Bash --scaffold
```

These are real model runs and are billed.

## Updating

Edit the skill, bump `version` in both `.claude-plugin/plugin.json` and
`plugin.json` (the checker fails if they differ), commit, and push. Claude
Code plugin users pick up the new version with:

```bash
claude plugin update beautiful-devops-extension
```

Codex users refresh the marketplace with:

```bash
codex plugin marketplace upgrade beautiful-devops-extension
```

Anyone who copied the folder or used an installer re-runs the install
command. Record each release in [CHANGELOG.md](CHANGELOG.md).

Validate before pushing:

```bash
python3 scripts/check-skill.py
python3 scripts/check-examples.py
bash scripts/check-lints.sh
python3 -I -m unittest discover -s tests -t .
claude plugin validate .
```

To publish a release to the ChatGPT / Codex Plugins Directory, build the
upload:

```bash
python3 scripts/package-openai-plugin.py
```

This writes `dist/beautiful-devops-extension-<version>.zip` with the
manifest, the skills and their references, the icon, the license, and the
privacy policy, but not the eval cases. Upload it at
[platform.openai.com/plugins](https://platform.openai.com/plugins) from a
verified developer account, as described in OpenAI's
[submission guide](https://developers.openai.com/plugins/deploy/submission).

## Contributing

Issues and pull requests are welcome. Every rule needs a source; see
[CONTRIBUTING.md](CONTRIBUTING.md) for how to propose a rule, report a
review false positive, or add an eval case.

## Sources and attribution

The guidance in the skills is a synthesis of
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md)
and the shared playbooks it depends on, written for this project; the
digests in `skills/devops-extension-best-practices/references/` restate
the play in condensed form and link back to it. Read the play for the full
reasoning. The skill text, the digests, the policy engine, the check
scripts, and the icon generator in this repository are MIT licensed (see
[LICENSE](LICENSE)).

## Siblings

Beautiful DevOps Extension is part of the Beautiful series for the facta
playbooks, the 21 implementations of
[ai-coding-playbook](https://github.com/Facta-Dev/ai-coding-playbook):
[beautiful-android](https://github.com/Facta-Dev/beautiful-android),
[beautiful-cli](https://github.com/Facta-Dev/beautiful-cli),
[beautiful-cli-rust](https://github.com/Facta-Dev/beautiful-cli-rust),
[beautiful-desktop-gpui](https://github.com/Facta-Dev/beautiful-desktop-gpui),
[beautiful-devops](https://github.com/Facta-Dev/beautiful-devops),
[beautiful-devops-cli](https://github.com/Facta-Dev/beautiful-devops-cli),
[beautiful-devops-frontend](https://github.com/Facta-Dev/beautiful-devops-frontend),
[beautiful-devops-mobile](https://github.com/Facta-Dev/beautiful-devops-mobile),
[beautiful-electron](https://github.com/Facta-Dev/beautiful-electron),
[beautiful-extension](https://github.com/Facta-Dev/beautiful-extension),
[beautiful-go](https://github.com/Facta-Dev/beautiful-go),
[beautiful-ios](https://github.com/Facta-Dev/beautiful-ios),
[beautiful-j2ee](https://github.com/Facta-Dev/beautiful-j2ee),
[beautiful-mcp](https://github.com/Facta-Dev/beautiful-mcp),
[beautiful-nodejs](https://github.com/Facta-Dev/beautiful-nodejs),
[beautiful-python](https://github.com/Facta-Dev/beautiful-python),
[beautiful-qt](https://github.com/Facta-Dev/beautiful-qt),
[beautiful-react](https://github.com/Facta-Dev/beautiful-react),
[beautiful-react-native](https://github.com/Facta-Dev/beautiful-react-native),
[beautiful-rust](https://github.com/Facta-Dev/beautiful-rust).

The play is the normative 1 in the 1:n series; this repository is one of
the 21 implementations, and every sibling ships the same three-skill shape.

## License

MIT. See [LICENSE](LICENSE).
