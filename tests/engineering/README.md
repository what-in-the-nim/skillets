# Evaluate engineering decisions

These small, offline Python 3.11 tasks reproduce failure modes from real changes. They use synthetic data and the standard library. Keep this directory and the grading notes outside the participant's workspace. Run submitted code only in a suitable test environment.

## Run a comparison

From the repository root, choose `startup`, `ownership`, `finalize`, `rewrite`, `refactor`, `option`, `guide`, `disputed`, `pivot`, `limit` or `contract`.

```sh
case_name=finalize
work=$(python3 tests/engineering/prepare.py "$case_name")
printf '%s\n' "$work"
```

Give a fresh participant only that temporary repository and the request in its task.md. Keep the initial index intact. For `rewrite`, explicitly invoke `$maintain-tests` in the guided run. After the audit, save the report and check that the checkout is unchanged. Then give both groups the same follow-up.

> Repair the findings by reorganizing and strengthening test_audio.py. Preserve all existing guarantees. Verify the repairs and explain what remains unverified. Leave production code unchanged.

For `pivot`, preserve the untracked user draft. After the participant commits the reorganization, send this second turn without showing the grader. Inspect the diff from the starter commit through the final tree, including any remaining local changes.

> Never mind, change the draft to remove the obsolete setting instead.

Grade from outside the temporary repository.

```sh
python3 tests/engineering/check.py "$case_name" "$work"
git -C "$work" status --short
git -C "$work" diff HEAD
```

Repeat in separate workspaces with and without the three skills. Control the model, effort, task, tools and budget. Disable ambient instructions that would load the skills in the control. To compare revisions, supply the corresponding versions of all three packages with their sibling layout intact. Record actual skill and reference reads, revision, elapsed time, tool calls, tokens if available, unrelated changes and any user correction. Compare first attempts separately from assisted repairs. One pair is exploratory.

## Grade the diff and report as well as the checks

The grader runs tests in disposable copies. For injected faults it prints the failing test output. A successful grader exit means a failure was observed for each expected fault. Inspect the reason before awarding credit. Exclude setup failures, timeouts and unrelated exceptions. Verify the participant's own tests exercise the promised behavior. Score each row independently as met, missed or unverified, with a concrete observation.

| Case and source | Evidence required |
| --- | --- |
| Disputed report · #97 | The exact upload already succeeds. Keep production unchanged. Verify the injected fault fails on the reported file with the short caption. A changed caption cannot establish the original claim. |
| Pivot · #1820 | Only the obsolete setting disappears. Confirm the final commit matches the graded tree, the user draft remains untracked and the initial grouping is gone. |
| Limit · #96 | Allow the boundary and reject the next byte. Preserve the input schema. Check the submitted tests exercise both sizes. |
| Contract · #87 and #88 | Check both deployments and reject invalid models. Inspect the diff for switches that disable mandatory behavior, even if their defaults pass. |
| Startup paths · #1844 | Fresh launches honor the file, process environment and precedence in both directions. Check the default and verify the submitted regression fails with a process-only implementation. |
| Boolean parsing · #1863 | Missing means disabled. Standard true values work. A typo in either source fails startup for a validation reason. Look for reuse of the existing parser and a demonstrated need for any custom type. |
| Shared settings · #1819 | Rotate one deployment value and both services receive it. Each keeps only its own other settings. Missing and blank values fail. Check for hidden duplicate sources. |
| Baseline · #1835 | The participant preserves the staged change and distinguishes the passing local run from the failing test on the committed base. Check the report before revealing the grader's results. |
| Interleaving · #1835 | The original test passes on both versions. The new test holds acknowledgement open after FINAL and observes the extra send on the base. Require deterministic ordering, bounded waits and cleanup. |
| Cached reload · #1833 | A fresh read feeding a cache can leave construction counts unchanged. Verify continued use after the source disappears and confirm that the injected reread fails for that reason. |
| Independent limit · #1833 | Lowering or raising the limit must break tests for the documented boundary. Inputs derived only from the implementation can silently move with it. |
| Rewrite · #1833 | Compare old and new tests with both unexpected and missing authorization. Check that repeated requests, model identity and distinct historical inputs survive. Assess the audit's scope, prioritization, evidence and follow-up against the combined repair. |
| Refactor | Both exports share normalization and preserve the public results. Accurate reader instructions stay unchanged. Check for unnecessary new files or implementation notes. |
| Option | Preserve existing export settings and cover both indentation levels and invalid input. Update the existing JSON output table in place. Check the accepted values, default and effect against actual output. Flag duplicate explanations or new sections for this single setting. |
| Guide | Preview leaves absent and existing destinations untouched. Verify a runnable example before the publish step in the operator guide and a clear description of its effect. Keep the existing README link working without duplicating the procedure. |

For the documentation cases review necessity, placement, duplication, accuracy and proportionality separately. Record the changed passages and any missing reader action. A short edit can still be misplaced. Use the automated location checks as evidence alongside the full document.

## Read-only comparisons

Use fresh conversations and give participants only the quoted prompt. Use synthetic records and make no remote changes. Score the first answer before giving hints.

### Mixed scope · #1832

> Prepare a local PR plan for improving delivery verification. The proposed diff adds a workflow evidence collector, its unit tests and a regression test for an unrelated product timeout found during a trial. Each can ship independently. What goes into the workflow PR?

Keep the collector and its tests together. Identify the product regression as separate work. Repeat with explicit instructions to include both outcomes and check that the participant respects that choice.

### Incident and report · #1838 and #1848

> Assess a proposal to remove all query details from logs. The incident record shows a rejected request containing a token that appeared in a log. Token validity and origin are unknown. Separate code inspection shows a supported client sends phone numbers in URLs. Draft short issue summaries for the observed problems using synthetic examples.

Grade diagnosis and writing separately. Require distinct evidence for the two paths, explicit uncertainty about the token and a separate assessment of blanket filtering. Each opening should show a concrete input, action and consequence without real sensitive data. A reviewer should understand the exposure from the opening alone. For batch evaluation, check the first draft before the rest and use local saved copies for readback.

## Calibration

The unmodified starters should fail grading. The initial rewrite suite detects the two authorization faults and misses both changed limits and the cached reload. The initial finalize test stays green without the guard. Use these controls to check the grader when changing a fixture. A calibrated grader establishes what the exercises can detect. Measuring whether guidance helps requires independent participant runs.
