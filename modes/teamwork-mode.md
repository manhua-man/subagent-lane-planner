# Mode: /teamwork (Long-Horizon Milestone and Spec-Driven Delivery)

Use for `/teamwork`, multi-stage projects, repository-wide migrations, or open-ended engineering undertakings. Apply the [main task loop](../SKILL.md#auxiliary-command-modes) and [delegation guidance](../references/delegation.md).

- Align on scope before broad edits: when requirements, architecture, or acceptance criteria are ambiguous, conduct a concise scoping pass to lock goals, non-goals, constraints, and milestones first. Skip scoping only when the user explicitly supplies a complete spec or asks to proceed directly.
- Structure execution into verifiable milestones with clear entry/exit checks. Persist key decisions, scope, and evidence in a [living task plan](../references/plan-artifact-template.md) so long-running work survives context compaction or session handoffs.
- Separate orchestration, implementation, and auditing: keep the main conversation focused on project direction, milestone tracking, and user alignment while delegating specialized research, coding, and audit work according to host capabilities.
- Enforce milestone gates: independently audit artifacts and run relevant acceptance checks before advancing to the next stage; never treat a worker's completion claim as a passed gate.
- Adapt milestones when real evidence invalidates earlier assumptions, and surface scope trade-offs or genuine blockers to the user instead of silently cutting requirements.
