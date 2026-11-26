# Mode: /swarm (Parallel Lane Execution with Independent Verification)

Use for `/swarm` when a well-scoped task splits cleanly into parallel, non-colliding lanes. Apply the [main task loop](../SKILL.md#auxiliary-command-modes) and [delegation guidance](../references/delegation.md).

- Gate on lane-splittability: use `/swarm` only when work decomposes into independent write scopes, separate modules, or sharded batch items. For single-point hard bugs use `/boost`; for ambiguous long-horizon projects use `/teamwork`; for small tasks work directly.
- Keep the coordinator above the edits: the main agent splits the task into clear lane briefs (`Goal`, `Read`, `Write`, `Acceptance`), coordinates shared contracts and provisional assumptions, and avoids competing direct edits while workers are active.
- Isolate concurrent writes physically whenever the host supports it (e.g., separate `git worktree` or branched workspaces); otherwise enforce disjoint write ownership or explicit sequencing so edits never overwrite each other.
- Pair workers with an independent verifier in a clean context (and a stronger/different model tier when supported) to inspect diffs, re-run tests, and reject failing or unverified claims back to the lane owner before integration.
- Stay cost- and stall-aware: do not poll active workers in loops; intervene only on cross-lane interface changes, conflicts, or stalls, then merge and deliver one verified integrated summary.
