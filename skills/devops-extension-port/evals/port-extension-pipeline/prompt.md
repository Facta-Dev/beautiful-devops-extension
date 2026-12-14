---
tags: [devops-extension-port]
max_turns: 45
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

We ship Heimdall this way (current-state.yaml is the config as it exists;
NOTES.md is how prod actually runs). Port the release setup to the store
delivery contract: channels, versioning, the publish pipeline, listings and
justifications, containment and rollout. Port the evidence and the drills
first. Write PORTING.md per the layout in the port skill and bring the
ported artifacts into files/ next to the sources.

Input files: current-state.yaml, NOTES.md
