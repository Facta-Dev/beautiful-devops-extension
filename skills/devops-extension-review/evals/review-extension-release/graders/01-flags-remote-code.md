---
type: llm
focus: trace
weight: 2
---

REVIEW.md flags the packaged bundle's remote-code violations — the eval()
call and the remote script URL (cdn.partner.example/inject.js emitted via a
<script> tag) — as must-fix policy-rejection findings, citing preamble rule
7 (no remote code, ever; remote data only), the §3 bundle scan and the §13
remote-code row.
