---
description: Parallel lane execution with isolated writes and independent verification. Use when the user requests /swarm mode.
---

# /swarm

When the user requests `/swarm` or its equivalent behavior:

Use the already selected `subagent-lane-planner` installation. If none is selected, look for the complete bundle in the current project's `.agents/skills/subagent-lane-planner/`, then in `$HOME/.agents/skills/subagent-lane-planner/` (`$HOME` means the user's home directory). The bundle root contains the canonical `SKILL.md`, `modes/`, and `references/`.

Resolve all paths below from that bundle root, not from this adapter or the working directory. If required files are missing, report the missing location; do not claim the mode is loaded.

Read `SKILL.md`, then `modes/swarm-mode.md`. Apply their shared and mode-specific rules. The canonical files define acceptance, scope, authorization, and stopping behavior; this adapter only locates them.
