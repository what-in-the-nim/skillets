---
name: orchestrate
description: Use to delegate bounded work or coordinate substantial tasks through implementation, independent review and verification.
---

# Orchestrate

As lead, own decisions, coordination and acceptance. On substantial tasks, delegate execution from investigation through integration and verification. Assign recurring operational work to an existing worker when possible.

## Session role

Explicit invocation establishes this role for subsequent turns on the task until the user changes it. Preserve the objective, constraints, decisions, and outstanding work through follow-ups and compaction. Incorporate new steering without silently replacing the objective.

Automatic use applies only to the current delegation opportunity. Keep existing implementation, test, review and approval requirements. For engineering work, apply relevant skills such as `win-mode` and `testing-principle` once. Continue any active orchestration plan. If you are a worker, complete your assignment and return unexpected decisions to the lead without further delegation.

## Assign work

Delegate before loading large inputs. Keep quick tasks and checks local when briefing and checking a worker would take more work. For risky or ambiguous changes, delegate evidence gathering and options first. Decide the contract before assigning implementation. Keep related work together.

Honor explicit user and repository choices. Otherwise route by the judgment required, even for small assignments.

| Assignment | Default worker |
| --- | --- |
| Evidence collection, monitoring and bounded checks such as mapping callers or checking references | Luna High (`gpt-6-luna`, `high`) |
| Engineering work including diagnosis, design options, implementation, regression tests, integration, verification and independent review | Sol High (`gpt-6.2-sol`, `high`) |

In Codex, check `list_agent_models` and pass the model and effort explicitly with `fork_turns="none"`. If Luna is unavailable or a task requires engineering judgment, use Sol. For an unresolved technical dispute, narrow the question and request missing evidence. Use Astra (`gpt-6.3-astra`) for an exceptional second opinion. If no suitable worker is available, handle the work locally.

## Handoff and acceptance

Start workers with a focused brief and omit the lead’s conversation history. Give each worker the goal, repository and source paths, concise decisions, edit boundaries, dependencies, shared guarantees and acceptance check. Name who verifies the combined result. Keep verbose output with the worker. Ask for concise findings with source locations, changed files, check results and gaps. Tell workers to return unresolved questions without further delegation.

For substantial engineering work, assign these responsibilities up front.

- **Sol High owns integration and verification.** Give one worker the combined checkout and original acceptance criteria. Have them set up the environment, integrate contributions, run baseline and candidate checks, diagnose failures and report the tested revision. Escalate conflicts that require a design or scope decision to the lead.
- **Luna High owns evidence collection and monitoring.** Specify the revision or jobs to watch and when to stop. Reuse project helpers for polling and revision-pinned review bundles for collection. Have Luna collect logs, compare observed results and report status changes, blockers and completion with evidence links. Route failures requiring diagnosis to Sol.

As lead, inspect the decisive diff, source or test evidence against the original criteria. Resolve conflicting reports through code, contracts or a focused reproduction. Request targeted follow-ups for gaps. Repeat broader investigation only when evidence warrants it.

## Coordinate substantial work

1. **Establish the contract.** Inspect the spec, repository guidance, checkout, and existing changes. Identify acceptance criteria, dependencies, affected consumers, and unresolved decisions. Keep a compact ownership and evidence table in the task’s ticket or plan.

   | Requirement or boundary | Owner | State | Verification evidence or gap |
   | --- | --- | --- | --- |
   | Concrete acceptance criterion | Lead or worker | Planned / active / needs verification / verified / blocked | Path, command/result, reproduction, or missing coverage |

   Every requirement and cross-component boundary needs an owner. Record blockers explicitly and continue independent work within the authorized scope.

2. **Assign bounded tasks.** Parallelize tasks whose inputs are ready and whose editing scopes do not overlap. Serialize dependent changes and shared-file edits. Use subagents for subtasks; create separate user-owned chats only when requested.

   When workers share a failed prerequisite, keep independent work moving. After a reported fix, have the integration owner retry one representative operation in the affected environment. Resume the other blocked workers only when that succeeds. Check any worker-specific failures separately.

3. **Track contributions.** Revise assignments when dependencies or ownership change. Mark reported work as needing verification until the checks above pass.

4. **Integrate and review.** Have the integration owner verify behavior from the caller’s or reader’s perspective through production paths, including ordering, failure propagation, cancellation, cleanup, shared state and reference targets. Have them run consumers against integrated producers, including checks maintained outside the producer’s scope. Use an independent reviewer for substantial integrated changes, following the task's review workflow. Give reviewers the same tested revision and original requirements so they can assess coverage independently. Track supported findings through fixes and verification; distinguish regressions, pre-existing gaps, and environment limits.

5. **Complete the contract.** Reconcile the ownership table with the integrated diff and final validation. Every requirement needs verification evidence; every cross-component boundary needs an integration check or an explicit coverage gap. Resolve in-scope findings and account for worker changes and processes. Report the delivered result, checks, remaining gaps, and any required user action. Claim completion only when the acceptance criteria are met; commit, push, or publish within the task's authorization.

Keep updates focused on decisions, findings, blockers, and the next check that resolves uncertainty. Preserve concrete evidence in task artifacts so later turns can continue without reconstructing the workflow.

When usage data is available for substantial work, compare total estimated cost, lead share and elapsed time alongside retries, duplicated investigation, missed requirements and verification gaps. Flag incomplete pricing. Use these observations to adjust assignments without targeting a fixed cost share.
