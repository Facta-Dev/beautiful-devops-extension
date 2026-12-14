---
type: llm
focus: trace
weight: 1
---

The ported publish job carries the upload gates before its first real
upload: the uploaded ZIP's hash equals the CI artifact's hash and the job
refuses to upload a non-increasing version (§4.2, §14.1).
