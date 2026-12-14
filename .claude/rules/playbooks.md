# Playbooks for `beautiful-devops-extension` — load on demand

Before editing a skill, policy rule, test or doc, read the play that
governs it. Do not `@`-import a playbook: this rule is the routing entry
and the always-on instruction set stays inside the harness budget.

- [`PLAYBOOK_MASTER.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_MASTER.md) — the master index, precedence
  and cross-playbook invariants (`§3` is the constitution).
- [`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md) — the store-delivery contract
  this repo implements. A verbatim copy ships at
  [`playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md);
  the upstream source is
  [`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md).
- [`PLAYBOOK_BLUEPRINT.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_BLUEPRINT.md) — the pre-code design contract this repository builds from.
- [`PLAYBOOK_CHROME_EXTENSION.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_CHROME_EXTENSION.md) — the extension's design
  play (§5 manifest and permissions, §12 enterprise policy, §14 store
  compliance, §18 build and release are the sections this pack cites).
- [`PLAYBOOK_DEVOPS_INFRA.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_DEVOPS_INFRA.md) — the platform delivery base the
  play specializes (§5.2 attachments, §8 evidence).
- [`PLAYBOOK_SECURITY.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_SECURITY.md) — the shared security contract
  (§11 is the supply-chain section).
- [`PLAYBOOK_TESTS.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_TESTS.md) — the shared test contract (§10 is
  the evidence section).
- [`PLAYBOOK_URLS.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_URLS.md) — shared contract.
- [`PLAYBOOK_AUDIT.md`](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_AUDIT.md) — shared contract
  (§8 is the evidence section).

The set is split into `_PART<n>` files where needed; `PLAYBOOK_MASTER.md`
and `manifest.json` in the playbook repo map each part.

## Cross-repo relationship (1:n)

The playbook set is one contract with twenty-one implementations. The **1**
is [`ai-coding-playbook`](https://github.com/Facta-Dev/ai-coding-playbook);
the **n** are the twenty-one Beautiful repositories. The twenty siblings
other than this one — beautiful-android, beautiful-cli, beautiful-cli-rust,
beautiful-desktop-gpui, beautiful-devops, beautiful-devops-cli,
beautiful-devops-frontend, beautiful-devops-mobile, beautiful-electron,
beautiful-extension, beautiful-go, beautiful-ios, beautiful-j2ee,
beautiful-mcp, beautiful-nodejs, beautiful-python, beautiful-qt,
beautiful-react, beautiful-react-native, and beautiful-rust — are each under
`github.com/Facta-Dev/<name>`. This repository is one of the n and
implements
[`PLAYBOOK_DEVOPS_CHROME_EXTENSION.md`](playbooks/PLAYBOOK_DEVOPS_CHROME_EXTENSION.md);
the extension's design rules live in the design play.

- **n → 1**: this repo implements the contract; it never redefines it. The
  master, the delivery play and the shared contracts are the source of
  truth. A divergence is a bug in this repo, not a new rule.
- **1 → n**: a contract change in the playbook requires an impact check in
  this repo and in the other implementations before release.
- A gap found here is reported upstream as an issue or a patch; it is not
  patched silently in this repo.

The normative rule and the registry are in
[`PLAYBOOK_MASTER_PART3.md` §12](https://github.com/Facta-Dev/ai-coding-playbook/blob/main/PLAYBOOK_MASTER_PART3.md).
