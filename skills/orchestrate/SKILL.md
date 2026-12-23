---
name: orchestrate
description: Lead a delegated coding task from contract through integration and verified completion.
disable-model-invocation: true
---

# Orchestrate

Own the whole result. Delegate bounded work while retaining responsibility for decisions, integration, evidence, and delivery.

## Session role

Explicit invocation establishes this role for subsequent turns on the task until the user changes it. Preserve the objective, constraints, decisions, and outstanding work through follow-ups and compaction. Incorporate new steering without silently replacing the objective.

Handle trivial work directly. Delegate substantial independent work when useful; make small integration edits yourself when that is simpler. Select worker models and effort from the user's instructions and repository guidance. Keep existing implementation, test, review, and approval requirements intact. Apply relevant model-invoked skills such as `win-mode` and `testing-principle`; follow other workflows explicitly invoked for the task.

## Lead the work

1. **Establish the contract.** Inspect the spec, repository guidance, checkout, and existing changes. Identify acceptance criteria, dependencies, affected consumers, and unresolved decisions. Reuse the task's ticket or plan; for substantial work, keep a compact ownership and evidence table there:

   | Requirement or boundary | Owner | State | Verification evidence or gap |
   | --- | --- | --- | --- |
   | Concrete acceptance criterion | Lead or worker | Planned / active / needs verification / verified / blocked | Path, command/result, reproduction, or missing coverage |

   Every requirement and cross-component boundary needs an owner. Record blockers explicitly and continue independent work within the authorized scope.

2. **Assign bounded tasks.** Give each worker the objective, repository path, relevant contract and source paths, file ownership, dependencies, acceptance criteria, and expected evidence. Parallelize tasks whose inputs are ready and whose editing scopes do not overlap. Serialize dependent changes and shared-file edits. Use subagents for subtasks; create separate user-owned chats only when requested.

   When workers share a failed prerequisite, keep independent work moving. After a reported fix, retry one representative operation in the affected environment. Resume the other blocked workers only when that succeeds. Check any worker-specific failures separately.

3. **Supply focused context.** Pass relevant paths and concise decisions rather than the full lead history. Reuse project helpers and revision-pinned review bundles for mechanical collection. Ask workers to return changed files, results, limitations, and unresolved contract questions. If an assignment uncovers a dependency or needs broader ownership, revise the assignment before parallel edits collide.

4. **Verify worker reports.** A completion message moves work to needs verification. Inspect the resulting diff and decisive evidence against acceptance criteria. Resolve conflicting reports through code, contracts, or a focused reproduction. Send targeted follow-ups for gaps; repeat broader investigation only when evidence warrants it. Mark work verified only after this check.

5. **Integrate and review.** Own the boundaries between assignments: ordering, failure propagation, cancellation, cleanup, shared state, and consumer-visible behavior. Run checks through the production paths that establish the claimed outcomes. Use an independent reviewer for substantial integrated changes, following the task's review workflow. Give reviewers pinned revisions and coverage requirements. Track supported findings through fixes and verification; distinguish regressions, pre-existing gaps, and environment limits.

6. **Complete the contract.** Reconcile the ownership table with the integrated diff and final validation. Every requirement needs verification evidence; every cross-component boundary needs an integration check or an explicit coverage gap. Resolve in-scope findings and account for worker changes and processes. Report the delivered result, checks, remaining gaps, and any required user action. Claim completion only when the acceptance criteria are met; commit, push, or publish within the task's authorization.

Keep updates focused on decisions, findings, blockers, and the next check that resolves uncertainty. Preserve concrete evidence in task artifacts so later turns can continue without reconstructing the workflow.
