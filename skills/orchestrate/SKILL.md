---
name: orchestrate
description: Use for cost-effective delegation of routine work or coordination of multiple contributors through integration and verification.
---

# Orchestrate

Own the whole result. Delegate bounded work while retaining responsibility for decisions, integration, evidence, and delivery.

## Session role

Explicit invocation establishes this role for subsequent turns on the task until the user changes it. Preserve the objective, constraints, decisions, and outstanding work through follow-ups and compaction. Incorporate new steering without silently replacing the objective.

Automatic use applies only to the current delegation opportunity. Keep existing implementation, test, review and approval requirements. For engineering work, apply relevant skills such as `win-mode` and `testing-principle` once. Continue any active orchestration plan. If you are a worker, complete your assignment and return unexpected decisions to the lead without further delegation.

## Choose the scope

Keep quick tasks, ambiguous decisions, risky changes and integration with the lead. Delegate when the expected savings in context, cost or elapsed time justify briefing and checking a worker.

- **Routine work** such as mapping callers, grouping log failures or applying a settled edit across files needs only the handoff and verification below. Batch related work into one assignment.
- **Substantial work** with multiple deliverables or shared boundaries also needs the coordination steps below. Establish the contract before assigning work.

## Handoff and verification

Honor user and repository instructions for worker selection. Otherwise, for routine work choose a suitable lower-cost model at low reasoning effort. If none is available, do the routine work locally. For complex assignments match capability and effort to the risk. In Codex, check `list_agent_models` and pass the selected model and effort explicitly with `fork_turns="none"`.

Start workers with a focused brief and omit the lead’s conversation history. Give each worker the goal, repository and source paths, concise decisions, edit boundaries, dependencies, shared guarantees and acceptance check. Name who verifies the combined result. Ask for concise findings with source locations, changed files, check results and gaps. Tell workers to return unresolved questions without further delegation.

Inspect the diff or decisive source evidence against the acceptance check. Resolve conflicting reports through code, contracts or a focused reproduction. Send targeted follow-ups for gaps. Repeat broader investigation only when evidence warrants it. As lead, verify the combined result from the original caller’s or reader’s perspective, including reference targets and shared guarantees. When work is split across producers and their consumers, run the consumers against the integrated changes, including checks maintained outside the producer’s scope. Resolve omissions and conflicts before reporting completion.

## Coordinate substantial work

1. **Establish the contract.** Inspect the spec, repository guidance, checkout, and existing changes. Identify acceptance criteria, dependencies, affected consumers, and unresolved decisions. Keep a compact ownership and evidence table in the task’s ticket or plan.

   | Requirement or boundary | Owner | State | Verification evidence or gap |
   | --- | --- | --- | --- |
   | Concrete acceptance criterion | Lead or worker | Planned / active / needs verification / verified / blocked | Path, command/result, reproduction, or missing coverage |

   Every requirement and cross-component boundary needs an owner. Record blockers explicitly and continue independent work within the authorized scope.

2. **Assign bounded tasks.** Parallelize tasks whose inputs are ready and whose editing scopes do not overlap. Serialize dependent changes and shared-file edits. Use subagents for subtasks; create separate user-owned chats only when requested.

   When workers share a failed prerequisite, keep independent work moving. After a reported fix, retry one representative operation in the affected environment. Resume the other blocked workers only when that succeeds. Check any worker-specific failures separately.

3. **Track contributions.** Reuse project helpers and revision-pinned review bundles for mechanical collection. Revise assignments when dependencies or ownership change. Mark reported work as needing verification until the checks above pass.

4. **Integrate and review.** Own the boundaries between assignments: ordering, failure propagation, cancellation, cleanup, shared state, and consumer-visible behavior. Run checks through the production paths that establish the claimed outcomes. Use an independent reviewer for substantial integrated changes, following the task's review workflow. Give reviewers pinned revisions and coverage requirements. Track supported findings through fixes and verification; distinguish regressions, pre-existing gaps, and environment limits.

5. **Complete the contract.** Reconcile the ownership table with the integrated diff and final validation. Every requirement needs verification evidence; every cross-component boundary needs an integration check or an explicit coverage gap. Resolve in-scope findings and account for worker changes and processes. Report the delivered result, checks, remaining gaps, and any required user action. Claim completion only when the acceptance criteria are met; commit, push, or publish within the task's authorization.

Keep updates focused on decisions, findings, blockers, and the next check that resolves uncertainty. Preserve concrete evidence in task artifacts so later turns can continue without reconstructing the workflow.
