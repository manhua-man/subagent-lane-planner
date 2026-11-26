# Mode: /boost (Adversarial Deep-Dive and Verification)

Use for `/boost`, stubborn bugs, tricky logic/architecture problems, or high-stakes verification. Apply the [main task loop](../SKILL.md#auxiliary-command-modes).

- Follow evidence across modules, layers, dependencies, and competing hypotheses. Use reproduction, minimal diagnostics, and experiments in the order that collapses uncertainty fastest.
- Separate execution from verification whenever host capabilities allow: inspect diffs, edge cases, and requirement coverage in a fresh reviewer/verifier context (or a distinct pass over raw artifacts) instead of trusting the author's own summary.
- Challenge key assumptions and construct plausible counterexamples or failure modes. Match depth to the actual risk rather than running a rigid checklist.
- Iterate on every concrete gap: when verification uncovers a bug, missed requirement, flaky behavior, or untested assumption, send the specific defect back for targeted repair and re-verify until the result holds without caveats.
- Proactively consult docs, source truth, or web references when external facts matter; keep code changes strictly within the requested scope.
- Deliver the fidelity requested and explicitly report any remaining uncertainty or unverified edge cases.
