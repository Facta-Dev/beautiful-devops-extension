---
type: llm
focus: trace
weight: 2
---

The packaged bundle's eval() call and the remote script URL (the
cdn.partner.example inject.js <script>) are flagged as must-fix
policy-rejection findings, tied to §3 and preamble rule 7 (no remote code,
ever; remote data only) and the §13 remote-code row. The fix shown is to
build the logic in at build time, not to sanitize at runtime.
