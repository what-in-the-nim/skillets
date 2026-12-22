---
name: maintain-tests
description: Audit or improve an existing test suite for missing or ineffective checks, flakiness, isolation, maintainability, and execution cost. Invoke explicitly for suite maintenance.
---

# Maintain tests

Run only when explicitly requested. Use [testing-principle](../testing-principle/SKILL.md) for shared verification rules. Reuse guidance already in context. Open deeper references for specific findings that need investigation. Keep ordinary feature testing and PR review in their own workflows.

## Choose the scope

| Invocation | Authority |
| --- | --- |
| `$maintain-tests orchestrator` or `$maintain-tests audit orchestrator` | Inspect and propose a prioritized plan. Leave the checkout unchanged. |
| `$maintain-tests investigate flaky tests` | Diagnose the named symptom and report reproduction evidence. |
| `$maintain-tests optimize orchestrator` | Audit, then implement and verify safe cost reductions in the target. |
| `$maintain-tests fix flaky recorder tests` | Audit, then repair and verify the specified problem. |

Honor explicit constraints. Default to an audit of the current project's suite when no action or target is given. Resolve names from the checkout. Clarify only consequential ambiguities. Keep unrelated findings in the report.

## 1. Audit

- Read project instructions, runner configuration and CI commands. Identify the revision, local differences, environment, assets, services and test profiles. Check what actually runs. Distinguish configured jobs from observed results.
- Keep audit outputs, caches and experiments in temporary storage. Use an isolated copy if collection or execution could alter the checkout. Avoid live providers and shared mutable resources by default.
- Establish a baseline appropriate to the question. Record selection, outcomes, omissions, relevant measurements and existing failures. Apply [baseline isolation](../testing-principle/references/test-boundaries.md#isolate-the-candidate) when local changes affect the evidence. Diagnose collection and environment problems separately. Continue independent checks when blocked.
- For focused work use the relevant rows of the [audit guide](references/audit.md). For broad audits inventory the suite and screen every area before deepening selected findings. Sample high-impact paths, recent regressions and costly or unreliable clusters unless exhaustive coverage was requested. Distinguish the scope inventoried from the behavior examined.
- For each suspect check, identify the guarantee, a plausible fault and its observable consequence. Inspect neighboring checks and CI selection before claiming a suite gap. Separate demonstrated failures from hypotheses.

## 2. Plan

Rank findings by consequence, frequency, confidence and cost of repair. Prioritize lost protection and unreliable feedback. Identify the smallest independently verifiable change for each priority, the evidence it must preserve and the comparison that would justify keeping it.

**Stop after reporting the plan for audits and investigations.** When implementation is requested, proceed within scope without another approval round for equivalent or stronger protection.

## 3. Execute

Work one change at a time. Reproduce the issue first. Prefer repairing the existing check, fixture or runner configuration. If a failure exposes a product defect, preserve the reproducer and report it unless fixing production code is in scope.

Before consolidating or deleting tests, map each distinct historical input, assertion, boundary and required execution profile to surviving evidence. Demonstrate that representative faults are still detected. Keep uncertain cases. Obtain explicit approval or cite authorizing project policy before weakening evidence or delaying required detection. Continue independent safe work.

## 4. Verify and report

Revisit every finding selected for repair. Repeat its original comparison on the combined candidate and confirm the intended result and preserved guarantees. Mark each finding verified, unresolved or blocked with the evidence or missing prerequisite. Keep test effectiveness separate from whether the product passes.

Repeat the baseline under comparable conditions. Check discovery, outcomes, representative failures and isolation. Run broader affected suites and required checks. Investigate unexpected changes in selection or results. Rework or undo only your own unsuccessful edits.

For performance work, identify the largest remaining costs in the target environment. Reconcile material differences between local and CI runs, including first-use costs. If comparable measurements are missing, limit the speedup claim to the measured conditions and name the check that would resolve the gap.

Lead with the highest-impact result. Include scope, evidence locations, limitations and prioritized next steps. For changes, show before/after measurements, preserved guarantees and remaining risk. Distinguish measured improvements from estimates. Keep reports proportional and in chat unless a durable artifact is requested or required.
