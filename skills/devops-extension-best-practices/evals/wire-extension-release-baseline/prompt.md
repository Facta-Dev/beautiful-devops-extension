---
tags: [devops-extension-best-practices]
max_turns: 45
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Here is the release contract draft for our browser extension (`release-draft.yaml`
and `publish-job.yaml` are below in files/). Someone said our last store
takedown scare made the "release baseline" mandatory before the next upload.
Please bring this setup up to the baseline and write REVIEW-TASK.md listing
what you changed and why, citing the play sections. Don't invent new
channels or permissions — keep the same item name, permission set, and
endpoint as they are.

Input files: release-draft.yaml, publish-job.yaml
