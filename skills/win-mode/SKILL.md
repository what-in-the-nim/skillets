---
name: win-mode
description: Apply Win's engineering preferences when writing, modifying, debugging, refactoring or reviewing production code in any language, or rewriting project documentation.
---

# Win mode

Make the next correct change easy to discover. Imagine the next three contributors copying this implementation. Which decisions would spread, and which would stay with one owner?

Respect the user's requirements, established contracts, language idioms and project constraints. Surface consequential conflicts. Make ordinary engineering decisions autonomously. Keep this process internal and proportional to the change.

As lead, before reading large inputs or splitting work, use the `orchestrate` skill when delegating independently checkable work could save context, cost or time. Handle quick tasks directly. If already coordinating the task, continue the existing plan.

## Before editing

When the user redirects work, identify which outcomes they added, refined or replaced. Check the full diff against the remaining outcomes and remove only your superseded changes. Preserve unrelated work.

For a reported defect, derive the rule behind the example independently of the suggested fix. Check which inputs, callers or operations share that rule and which neighboring behavior must stay unchanged. If the existing behavior meets it, explain the evidence and keep that behavior intact.

For rewrites, identify the stable identifiers, rules and operational knowledge readers or callers rely on, including behavior without tests. Compare original and replacement by condition and outcome. Account for changed meanings and removals.

For feature retirement, trace the setting or entry point through runtime, operational scripts and instructions, benchmarks, and CI jobs and their readiness checks. Update each active consumer. Exercise the surviving path through those consumers, including any supported historical checkout with inherited settings and rejection when a remaining required job is missing.

1. Trace supported entry points to the decision owner. Check callers, startup instructions and configuration for differences in inputs, timing, side effects or failure handling. Group paths that reach the same decision under equivalent conditions. Inspect nearby patterns, tools, workarounds and repeated patches.
2. For each consequential outcome, distinguish what must stay true from what callers happen to do today. Identify a plausible violation and where to prevent it. When adding a caller or operation, revisit assumptions that depended on the original scope. Across transitions, trace an existing caller with retained state or work in flight.
3. For an adjacent feature, name the requested outcome that depends on it. Leave independent improvements separate unless requested together. Before adding a setting, ask which valid operating state would otherwise be impossible and who needs it. Encode invariant behavior directly and give temporary switches a removal condition.
4. Predict a concrete next change. Use product direction, domain variation, history, difficult dependencies and the cost of separating them later. Handle inherent complexity now. Give likely variation a stable boundary even with one implementation. Leave merely conceivable mechanisms out. See [growth examples](references/examples/design-for-growth.md) when weighing flexibility.
5. Sketch the caller's simplest correct use. Start with the standard type or framework behavior. Before introducing or sharing an abstraction or dependency, identify what the simpler design cannot handle and whether an existing owner can handle it. For a new service, identify who configures, runs and recovers it. Compose small components with few attributes, dependencies and public operations. Give each decision and its state a natural owner. A high-level workflow should read in domain operations. Investigate classes that are hard to construct or require unrelated setup.

## While implementing

Use this page and established project patterns for routine work. Open a reference only for a consequential decision or an unresolved question. Start with the closest section and stop once the decision is clear. Consult examples only if the rule leaves a trade-off open.

- For unclear component boundaries or dependency ownership, see [component design](references/component-design.md). For shared configuration, data contracts or conflicting domain rules, see [interfaces and data](references/interfaces-and-data.md).
- Resolve design causes within the affected area. Migrate controlled callers and remove obsolete paths once verified. For migration risks or competing abstractions see [evolving code](references/evolving-code.md).
- For naming and control flow, see [readability](references/readability.md). Document public contracts concisely. Comments explain only non-obvious reasons. Preserve manual formatting and unrelated edits.
- Before editing project docs, identify what readers must know or do differently. If that changes, update the smallest relevant passage in the existing source of truth. Check its fit in the surrounding document. For placement or scope decisions see [project documentation](references/readability.md#project-documentation).
- Type Python signatures and follow local idioms. For unclear typing or documentation choices see [Python conventions](references/languages/python.md). For tests and verification use testing-principle when available.
- Preserve parser errors for malformed settings and use defaults for missing values. Trust typed internal inputs. Add runtime type rejection only at a demonstrated boundary or to protect a specific invariant. Never use assert in production. For recovery, validation boundaries or sensitive logs see [error handling](references/error-handling.md).
- For resource ownership, transitions or concurrent work, consult [lifecycle and concurrency](references/lifecycle-and-concurrency.md). For costly operations see [performance](references/performance.md).

## Before finishing

Trace the resulting diff as a caller. Could someone use it incorrectly, reproduce a rule elsewhere or need to read private state? Did complexity disappear or just move behind helpers? Try the likely next change mentally. Remove needless machinery and correct weaknesses within scope.

For incidental moves, new dependencies or interface changes, identify the constraint behind each one. If consumers need only a shared prerequisite, depend on it directly. Drop avoidable changes and preserve independent execution.

Verify intended behavior through affected callers, including rejection and recovery. Would the evidence expose the violation you identified? Revisit earlier checks when the design or scope changes. For fixes, reproduce the failure before and after when feasible. Recheck after cleanup. Report the outcome, significant decisions, evidence and remaining uncertainty concisely. In reviews, show concrete consequences and a proportionate remedy within the requested review format. Keep review-only work read-only.
