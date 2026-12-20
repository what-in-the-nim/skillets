# Choose evidence by failure mode

Start with the required outcome, a plausible violation, and the observation that distinguishes them. Reuse checks that already establish the claim. Add a technique only when it resolves a distinct uncertainty. A test level identifies the boundary exercised. These techniques can apply at several levels.

## Which technique earns its cost?

| Problem | Technique | Why it helps | When to stop or choose another |
|---|---|---|---|
| Concrete business rule | Example | Makes intent and expected output explicit | An equivalent case already proves it |
| Same behavior, varied inputs | Parametrization | Shares the scenario and isolates failures by case | Actions or outcome structures diverge |
| Small finite domain | Exhaustive cases | Checks every combination against known expectations | Combinations or setup become costly |
| Large structured input space | Property-based testing | Explores combinations beyond named examples | A small table covers the contract |
| Persistent constraint | Invariant checks | Detects violations across states or transformations | The proposed rule lacks a domain basis |
| Complex algorithm | Independent reference | Exposes mistakes through a simpler derivation | Both approaches share the critical logic |
| History-dependent behavior | Stateful testing | Explores operation sequences | Calls are independent |
| Concurrent operations | Controlled interleaving | Forces a race at the shared boundary | Ordering cannot affect the outcome |
| Rewrite or migration | Differential comparison | Finds unintended changes on shared inputs | Intended differences need explicit expectations |
| Independently evolving consumers | Contract tests | Expose incompatible messages or behavior | One side supplies both actual and expected data |
| Recovery and retries | Fault injection | Exercises partial failure and cleanup | The component has no recovery obligation |
| Uncertain test sensitivity | Targeted mutation | Demonstrates whether a specific fault escapes | Original failure already demonstrates that fault |
| Structural rule | Type, lint, or architecture check | Enforces recurring constraints cheaply | The rule depends on subjective judgment |
| Performance requirement | Benchmark or resource check | Compares an agreed metric under representative load | No performance claim or meaningful baseline exists |

For example, a limit of 256 bytes suggests explicit empty, exact, and overflow cases. A lossless chunker also needs content and order preservation across sizes. An HTTP upload route adds a separate question about how it maps an overflow to a public error.

## When should it run?

| Situation | Verification | Reason |
|---|---|---|
| Editing | Focused case, group, or file | Short feedback loop |
| Completed implementation | Entire inexpensive suites and required checks | Broad protection without selection risk |
| Bug fix | Same regression check before and after | Establish that the fix addresses the defect |
| Shared dependency or uncertain impact | Broaden to all potentially affected consumers | Indirect failures escape local checks |
| Substantial refactor | Existing suites plus feasible comparisons | Preserve observable behavior |
| Critical decision | Challenge controls and target plausible mutations | High cost of false confidence |
| Valid CI evidence available | Check its scope, then investigate remaining gaps | Repeating identical work adds little |
| External operation | Authorized live profile plus deterministic default | Control cost and side effects |
| Optimizing verification | Capture baseline, change, compare guarantees | Detect lost sensitivity or isolation |
| Extended or scheduled run | Larger generated inputs, broad mutations, resilience or load | Explore beyond the routine budget |
| Release | Validate packaged artifact, upgrades, and critical journeys | Catch deployment-specific failures |

Promote an extended check when the change depends on its result. A concurrency capacity claim needs load evidence before acceptance. Cost alone cannot defer a required check. Use the project's profiles and budgets. These tables supply routine rationale. Explain material exceptions and trade-offs.
