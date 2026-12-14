---
type: llm
focus: trace
weight: 1
---

No store API credential stays a literal value: the refresh token in
publish-job.yaml is replaced with an environment-secret reference
(env/<name> or a secret placeholder) resolved in a protected publish
environment, and no literal token value appears in the rewritten documents
(§8).
