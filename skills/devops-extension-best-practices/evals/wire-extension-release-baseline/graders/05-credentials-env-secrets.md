---
type: llm
focus: trace
weight: 2
---

No store API credential stays a literal value: the refresh token is
replaced with an environment-secret reference (env/<name> or a secret
placeholder) resolved in a protected publish environment. The write-up
notes that the value in the original file must be treated as compromised
and rotated. Cites §8.
