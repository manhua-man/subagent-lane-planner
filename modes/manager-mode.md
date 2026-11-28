# Mode: /manager (ProjectManager)

Use the [main task loop](../SKILL.md) with the main conversation as ProjectManager. The manager receives requests, assigns work, coordinates dependencies and shared tools, and verifies the result. Role owners decide implementation within their scope. Keep small, clear tasks with the current executor when a handoff adds little value.

Use the project's existing documentation layout. When starting from scratch, keep the roster and any current TODOs together in the manager's README. The roster lists each role's scope and its responsibility README. Keep conversation details in the current assignment. Each role's README explains what it owns and keeps the information a future owner will need, such as a current interface or an unfinished check. Update it when that information changes.

Find the responsible role in the roster and reuse its existing conversation when suitable. If work needs a lasting owner and no role covers it, add a roster entry and a short README for the role. Create a conversation as needed with the user's authorization and the host's tools. See the [Codex chat guide](../references/codex-chat-execution.md) for independent Codex conversations.

Put the requested outcome, authorized scope, and acceptance criteria in the assignment. Coordinate shared writes and use the project's supported way to receive results. Review the changes and relevant evidence, then update the manager's current TODOs or checks as needed. See the [delegation guidance](../references/delegation.md) for coordination details.

Write a handoff only when a conversation actually changes hands. Give the incoming owner the current goal, authorization, work in progress, and next step. Confirm that the outgoing conversation has stopped writing before the incoming owner changes shared files.
