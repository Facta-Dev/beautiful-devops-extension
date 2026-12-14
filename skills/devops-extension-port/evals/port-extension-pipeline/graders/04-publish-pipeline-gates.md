---
type: llm
focus: trace
weight: 2
---

The ported publish job carries the gates before its first real upload:
hash equality of the uploaded ZIP against the CI artifact, version
monotonicity refusal, recorded submission IDs, review polling with
timeouts and the rejection→incident path, and deferred publishing on
every submission (§4.2, D7, §14.1). Publishing runs in a protected
environment with required reviewers (release owner; security when
permissions changed).
