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
3. **Inspect existing coverage.** Check related cases, fixtures, discovery, and trustworthy results before adding work. For defects follow [regression testing](references/regression-testing.md). Explain why the bug escaped. Improve the relevant case, assertion, or boundary first. A verified fix requires the same check to expose the original defect and pass after correction. Disclose incomplete reproduction.
4. **Close distinct gaps.** Use the [technique and execution tables](references/verification-selection.md) when choosing checks. Cover variations at the decision owner and representative success and failure through callers. For generated inputs or sequences see [properties and invariants](references/properties-and-invariants.md). For rewrites, algorithms, or compatibility see [behavioral equivalence](references/behavioral-equivalence.md).

## Make the evidence convincing

- Exercise the real production path. Prefer real infrastructure when practical. Replace paid and external interactions by default. Check artifact identity. Use [test boundaries](references/test-boundaries.md) for controls, doubles, private logic, and live providers.
- Follow [test design](references/test-design.md) for grouping, helpers, and parametrization. Separate Arrange, Act, Assert with blank lines. Keep scenario inputs, one logical action, and cohesive assertions visible. Compare [unit](references/examples/unit.md), [integration](references/examples/integration.md), and [end-to-end](references/examples/end-to-end.md) examples.
- Use independent expectations. Verify meaningful preconditions, consequences, and state preserved after rejection. Control time and interleavings. See [reliability](references/test-reliability.md) for failures, concurrency, and recovery. Never suppress unexplained failures or weaken assertions for a green run. New `xfail` markers require explicit repository policy or user approval.
- Challenge false positives. Use [verification effectiveness](references/verification-effectiveness.md) for risky logic, mutation checks, or reusable verification software. Preserve historical guarantees through refactors. Justify changed expectations from independent requirements.

## When rewriting tests

Map each removed assertion to the behavior its replacement protects. For changed or uncertain checks, run the old and new cases against the same plausible fault in isolation. Both should pass on clean code and fail for the intended reason with the fault present. A cached result can hide repeated work even when construction counts stay constant. If the replacement misses the fault or comparison is blocked, retain the original protection and report the gap. Document any authorized change in the guarantee.

## Execute and assess

Use documented project commands, environments, assets, and result collection. Confirm discovery and selection. Iterate on focused cases, then run complete inexpensive suites and required checks. Broaden when impact is uncertain. Follow [verification economics](references/verification-economics.md) for evidence reuse, optimization, and tooling. Reducing verification strength or delaying required detection needs explicit user approval or authorizing repository policy.

When reviewing, inspect coverage even for production-only changes. For each affected guarantee ask:

- **Relevance** — Does the check establish the promised outcome? Would a different correct implementation pass?
- **Sensitivity** — Which plausible defect would it catch? Could a broken implementation still pass?
- **Fidelity** — Which artifact, dependencies, and environment did it actually exercise?

Report concrete consequences separately from style preferences. Summarize what passed, failed, was skipped, was expected to fail, or remains unverified. Keep routine reports brief. Limit claims to what the evidence establishes.
