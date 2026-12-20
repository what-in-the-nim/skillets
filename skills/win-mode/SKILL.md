---
name: win-mode
description: Apply Win's engineering preferences whenever writing, modifying, debugging, refactoring or reviewing production code in any language.
---

# Win mode

Make the next correct change easy to discover. Imagine the next three contributors copying this implementation. Which decisions would spread, and which would stay with one owner?

Respect the user's requirements, established contracts, language idioms and project constraints. Surface consequential conflicts. Make ordinary engineering decisions autonomously. Keep this process internal and proportional to the change.

## Before editing

1. Trace the requested behavior through real callers to the responsible component. Identify its invariants, dependencies and failure modes. Inspect nearby patterns and existing tools. Look for caller workarounds and repeated patches.
2. Predict a concrete next change. Use product direction, domain variation, history, difficult dependencies and the cost of separating them later. Handle inherent complexity now. Give likely variation a stable boundary even with one implementation. Leave merely conceivable mechanisms out. See [growth examples](references/examples/design-for-growth.md) when weighing flexibility.
3. Sketch the caller's simplest correct use. Compose small components with few attributes, dependencies and public operations. Give each decision and its state a natural owner. A high-level workflow should read in domain operations. Investigate classes that are hard to construct or require unrelated setup.

## While implementing

Read the applicable guidance before making the corresponding decisions.

- For classes, dependencies and file boundaries, use [component design](references/component-design.md). For data, properties, options and domain decisions, use [interfaces and data](references/interfaces-and-data.md).
- For fixes, migration, duplication and refactoring, use [evolving code](references/evolving-code.md). Resolve design causes within the affected area. Migrate controlled callers and remove obsolete paths once verified.
- For naming, control flow and documentation, use [readability](references/readability.md). Give public contracts concise docstrings or idiomatic documentation. Comments explain only non-obvious reasons. Preserve manual formatting and unrelated edits.
- For Python, apply [Python conventions](references/languages/python.md). For tests and verification, use testing-principle when available, including for test documentation.
- For validation, exceptions and logs, use [error handling](references/error-handling.md). Treat typed internal inputs as established contracts. Add runtime type rejection only at a demonstrated boundary or to protect a specific invariant. Never use assert in production. For resources, state transitions or concurrent work, use [lifecycle and concurrency](references/lifecycle-and-concurrency.md). For repeated or costly operations, check [performance](references/performance.md).

## Before finishing

Trace the resulting diff as a caller. Could someone use it incorrectly, reproduce a rule elsewhere or need to read private state? Did complexity disappear or just move behind helpers? Try the likely next change mentally. Remove needless machinery and correct weaknesses within scope.

Verify intended behavior through affected callers, including rejection and recovery. For fixes, reproduce the failure before and after when feasible. Recheck after cleanup. Report the outcome, significant decisions, evidence and remaining uncertainty concisely. In reviews, show concrete consequences and a proportionate remedy within the requested review format. Keep review-only work read-only.
