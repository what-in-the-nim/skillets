---
name: testing-principle
description: Design, revise, optimize, or review tests across languages. Choose verification for changed behavior, diagnose escaped defects, and assess existing evidence even when a diff contains no tests.
---

# Testing principle

A test is an executable explanation of behavior. Identify the guarantee first. Choose the least expensive reliable evidence that would expose a violation. Preserve established guarantees as the implementation evolves.

Respect user constraints, repository validation rules, and language idioms. TDD governs sequencing. For pytest syntax use [pytest-skill](../pytest-skill/SKILL.md) when available.

## Decide what to prove

1. **State the guarantee.** Trace requirements to the code that establishes each outcome and the callers that expose it. Identify invariants, plausible mistakes, and observable consequences. Distinguish confirmed requirements from assumptions. Reason briefly for simple changes. For complex ones, map guarantees to failure modes, evidence, and gaps.
2. **Prevent recurring mistakes.** Prefer types, interfaces, constraints, isolation, and build rules that prevent invalid states or reject the wrong artifact automatically. Keep improvements proportional and in scope.
3. **Check the baseline.** Identify the intended base and candidate changes. Inspect related cases, fixtures, discovery and existing results. If other local changes could affect the outcome, follow [baseline isolation](references/test-boundaries.md#isolate-the-candidate) before relying on a pass.
4. **Account for distinct paths.** Cover variations at the decision owner and representative success and failure through callers. For each materially different path, identify existing evidence, add a check within scope or report the gap. Reuse evidence where the relevant behavior and wiring are equivalent.

## Choose the relevant guidance

For routine cases, use this page and nearby tests. Open the closest section for a specific risk or unanswered question. Read further only if a distinct gap remains. Keep required checks and evidence intact.

| Decision | Reference |
| --- | --- |
| Diagnose an escaped defect or repair a regression | [Regression testing](references/regression-testing.md) |
| Exercise startup, configuration, integrations, doubles, private logic or live providers | [Test boundaries](references/test-boundaries.md) |
| Choose between unfamiliar techniques or execution profiles | [Verification selection](references/verification-selection.md) |
| Generate inputs or operation sequences | [Properties and invariants](references/properties-and-invariants.md) |
| Verify optimizations, algorithms, implementation rewrites or compatibility | [Behavioral equivalence](references/behavioral-equivalence.md) |
| Test state transitions, concurrency, recovery, time or unexplained failures | [Reliability](references/test-reliability.md) |
| Rewrite or consolidate tests, challenge risky logic, use mutations or validate a verifier | [Verification effectiveness](references/verification-effectiveness.md) |

## Make the evidence convincing

- Exercise the real production path. Prefer real infrastructure when practical. Replace paid and external interactions by default. Check artifact identity.
- Reproduce the reported input, conditions and consequence. If the scenario passes, reconcile the discrepancy. A failure that depends on changing a material condition needs its own requirement and evidence.
- For confirmed defects, explain why the bug escaped. Improve the relevant case, assertion or boundary first. A verified fix requires the same check to expose the original defect and pass after correction. Disclose incomplete reproduction.
- Separate Arrange, Act, Assert with blank lines. Keep scenario inputs, one logical action, and cohesive assertions visible. For difficult grouping, helper or parametrization choices see [test design](references/test-design.md). If a concrete example would resolve the question, choose the closest one from [unit](references/examples/unit.md), [integration](references/examples/integration.md) or [end-to-end](references/examples/end-to-end.md).
- Use independent expectations. Would a wrong production constant change both the result and its expected value? Verify meaningful preconditions, consequences and state preserved after rejection. Control time and interleavings.
- Preserve historical guarantees. Justify changed expectations from independent requirements. Never suppress unexplained failures or weaken assertions for a green run. New `xfail` markers require explicit repository policy or user approval.
- When scoring rules change, rescore saved baseline and candidate outputs on the same cases under the same rules. Separate the effect of the rule change from the change in behavior. Label fresh runs separately and retain a failing example for each constraint that still matters.

## When rewriting tests

Map each removed assertion to the behavior its replacement protects. When replacing a direct observation with an indirect one, identify what could change while the new observation stays constant. For changed or uncertain checks, run the old and new cases against the same plausible fault in isolation. Both should pass on clean code and fail for the intended reason with the fault present. If the replacement misses the fault or comparison is blocked, retain the original protection and report the gap. Document any authorized change in the guarantee.

## Execute and assess

Use documented project commands, environments, assets, and result collection. Confirm discovery and selection. Iterate on focused cases, then run complete inexpensive suites and required checks. Broaden when impact is uncertain. Consult [verification economics](references/verification-economics.md) before reusing results, optimizing checks or introducing tooling. Reducing verification strength or delaying required detection needs explicit user approval or authorizing repository policy.

When reviewing, inspect coverage even for production-only changes. For each affected guarantee ask:

- **Relevance** — Does the check establish the promised outcome? Would a different correct implementation pass?
- **Sensitivity** — Which plausible defect would it catch? Could a broken implementation still pass?
- **Fidelity** — Which artifact, dependencies, and environment did it actually exercise?

Report concrete consequences separately from style preferences. Summarize what passed, failed, was skipped, was expected to fail, or remains unverified. Keep routine reports brief. Limit claims to what the evidence establishes.
