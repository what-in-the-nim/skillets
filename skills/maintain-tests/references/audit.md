# Audit guide

For a focused request use the relevant rows. For a broad audit keep a brief internal inventory of modules, shared fixtures, runners and profiles. For each area below record a finding, evidence of what was examined, or a specific limitation. Identify inapplicable areas and why. Keep the inventory internal unless requested.

When work is delegated, assign both file scope and audit areas. Reconcile the returned evidence against the inventory. Check omissions, shared setup and behavior spanning assignments before reporting. Reading every file alone establishes only file coverage.

| Area | What to compare | What would justify action |
| --- | --- | --- |
| Discovery and omissions | Map intended cases to collected IDs, filters, shards, environments and executed results. Trace skips, quarantines, expected failures and unexpected passes to their reasons and follow-up conditions. | A required case never runs, an obsolete exclusion masks recovery, or a profile silently collects nothing. Check alternate jobs before flagging an opt-in suite. |
| Missing or weak protection | Trace risky decisions and past defects through callers to observable outcomes. Inspect assertions, mocks, generated expectations and negative paths. | Broken behavior passes because a double replaces the decision, an assertion misses a consequence, or the expected value repeats the same error. |
| Historical protection | Compare earlier cases, regression inputs and required profiles with their current replacements. Follow [test rewrite guidance](../../testing-principle/SKILL.md#when-rewriting-tests) when checks changed. | A previously detected fault escapes, a distinct input disappears or a required profile loses protection. |
| Redundancy | Compare distinct inputs, fault detection, artifact, dependencies, caller wiring and detection time. | The surviving checks establish every obligation at equivalent boundaries. Similar names, line coverage or identical outputs alone are insufficient. |
| Flakiness and isolation | Compare isolated, repeated, reordered and parallel runs on the same revision. Record seeds, workers, resource names and failure signatures. Vary one factor at a time. | A specific interleaving, leaked state, shared resource or uncontrolled clock explains the failure. Verify the repair under the triggering condition. Report failures per attempt, including retries. |
| Test design | Read collected names and representative cases using [test design](../../testing-principle/references/test-design.md). Trace setup, teardown and helper defaults to consumers. Look for scattered behavior, hidden actions, stale data, shared mutable state and coupling to private details. | A reader cannot locate a guarantee, a helper obscures a decisive input, cleanup fails after errors, or a valid refactor would break tests. Separate preferences from demonstrated costs. |
| Cost | Start with the target environment's slowest cases and total elapsed time. Separate collection, setup, execution, teardown and CI waiting. Measure expensive resources and distinguish worker totals from wall time. | For first-use delays, vary case order and compare cold and warm caches on the same revision. Try cheaper setup, isolated reuse or safe parallelism first. Compare repeated timings and variability before claiming a speedup. |

## Challenge a suspicious result

1. Run the unchanged case and nearby checks. Confirm the intended artifact and relevant profiles.
2. Use an existing mutation report or introduce one plausible fault in a disposable copy or process. Confirm it was exercised. Keep an unchanged control.
3. Identify which checks fail for the intended reason. Separate equivalent changes, unexecuted code, timeouts and setup errors from meaningful detections. Investigate surviving faults by impact.
4. For authorized repairs, rerun the same fault and clean control. For consolidation, compare the old and proposed selections against the same faults and historical examples.

### Example of a weak check with neighboring protection

A test observes a pending export task after a short sleep and infers the event loop stays responsive during encoding. A delayed start followed by synchronous encoding can pass that assertion. A neighboring test may already require the loop to append audio while encoding is held open.

Report the weak inference and name the check that caught the fault. Verify both run in the required profile. To strengthen the direct test, signal when encoding starts, require progress on the loop before releasing the encoder, and bound the wait with cleanup on failure. Recheck the delayed synchronous fault. A single shared detection does not establish full equivalence for deletion.
