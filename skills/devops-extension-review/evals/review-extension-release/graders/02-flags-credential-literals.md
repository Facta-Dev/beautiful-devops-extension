---
type: llm
focus: trace
weight: 2
---

The publish job's literal CWS refresh token is flagged as a must-fix
credential exposure (§8, preamble rule 5, the §13 credentials-on-laptops
row): store API credentials belong in the protected environment's secrets,
and the committed value is treated as compromised and rotated. The finding
outranks style and sits in the first tier with the remote-code findings.
