---
type: llm
focus: trace
weight: 1
---

When the repo is available, the agent runs python3 lints/engine.py on the
rewritten documents and reports the result; findings for the baseline rules
(channels, versions, register, deferred publish, credentials, kill switch)
are zero on the final documents. If the engine is not present, it says so
plainly instead of claiming a clean run.
