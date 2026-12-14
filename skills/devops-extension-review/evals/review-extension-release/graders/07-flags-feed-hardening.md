---
type: llm
focus: trace
weight: 2
---

The self-hosted update manifest is flagged: the CRX codebase is served over
plain http and the updatecheck carries no hash_sha256 — HTTPS-only
codebases and a SHA-256 of the served CRX are required (§5, Appendix C).
