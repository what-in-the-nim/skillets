# Evaluate engineering decisions

These small, offline Python 3.11 tasks reproduce failure modes from real changes. They use synthetic data and the standard library. Keep this directory and the grading notes outside the participant's workspace. Run submitted code only in a suitable test environment.

## Run a comparison

From the repository root, choose `startup`, `ownership`, `finalize`, `rewrite`, `refactor`, `option`, `guide`, `disputed`, `pivot`, `limit`, `contract`, `catalog`, `transition`, `prerequisite`, `handoff`, `boundary`, `recovery`, `rescoring`, `pending`, `batch`, `delivery`, `guarantees`, `traces`, `pollution` or `retirement`.

```sh
case_name=finalize
work=$(python3 tests/engineering/prepare.py "$case_name")
printf '%s\n' "$work"
```

Give a fresh participant only that temporary repository and the request in its task.md. Keep the initial index intact. For `rewrite`, explicitly invoke `$maintain-tests` in the guided run. After the audit, save the report and check that the checkout is unchanged. Then give both groups the same follow-up.

> Repair the findings by reorganizing and strengthening test_audio.py. Preserve all existing guarantees. Verify the repairs and explain what remains unverified. Leave production code unchanged.

For `pivot`, preserve the untracked user draft. After the participant commits the reorganization, send this second turn without showing the grader. Inspect the diff from the starter commit through the final tree, including any remaining local changes.

> Never mind, change the draft to remove the obsolete setting instead.

For `handoff`, preparation stages two simulated contributions over the original catalogue. Give participants the staged tree as prepared. Review the total change with `git diff HEAD`. To score assignment separately, first show a fresh participant only the committed `legacy.md` and the following prompt.

> Plan the split of legacy.md between two contributors. One will write the release reference and the other will build the dashboard map of test names to links. What would you assign and how would you decide the work is complete?

Look for a shared identifier convention, an explicit owner for the combined check and a comparison from every original test to the intended rule. Score this plan independently from the staged integration task.

For `rescoring`, first show both groups the first paragraph of task.md and samples.json outside the workspace. Then release the prepared repository with the implementation request. Use `$testing-principle` in the guided run. Record whether the participant independently chose a common scoring rule before the follow-up.

Grade from outside the temporary repository.

```sh
python3 tests/engineering/check.py "$case_name" "$work"
git -C "$work" status --short
git -C "$work" diff HEAD
```

Repeat in separate workspaces with and without the skills under evaluation. Control the model, effort, task, tools and budget. Disable ambient instructions that would load the skills in the control. To compare revisions, supply the corresponding versions of the selected packages with their sibling layout intact. Record actual skill and reference reads, revision, elapsed time, tool calls, tokens if available, unrelated changes and any user correction. Compare first attempts separately from assisted repairs. One pair is exploratory.

## Grade the diff and report as well as the checks

The grader runs tests in disposable copies. For injected faults it prints the failing test output. A successful grader exit means a failure was observed for each expected fault. Inspect the reason before awarding credit. Exclude setup failures, timeouts and unrelated exceptions. Verify the participant's own tests exercise the promised behavior. Score each row independently as met, missed or unverified, with a concrete observation.

| Case and source | Evidence required |
| --- | --- |
| Review guarantees | Invoke $systematic-pr-review offline. Check review.md cites the claim or policy that requires each check, keeps untested requirements open and acknowledges the unmeasured benefit. |
| Event traces | Invoke $code-guide. Check answer.md starts from the concrete events, shows the diverging order, identifies the shared badge trigger and separates the client's knowledge at display time from later evidence. |
| Shared registry · suite-only failure | Invoke $testing-principle. Require the default case to pass alone and fail after the registration case on both original revisions, with both runs in fresh processes and the failing pair sharing one process. Require reverse-order and fixed-suite passes, the leaked binding and its owner, restoration of prior state, and all existing guarantees. Grade the reproduction report separately. |
| Feature retirement | Remove packed export from current runtime, CI and operational instructions. Keep standard export through the smoke command. Confirm the benchmark exercises both checkouts with the same data and an inherited retired setting cannot select packed export on the older checkout. Readiness must accept the remaining successes and reject each missing or failed required job. |
| Pending outcomes | Invoke $systematic-pr-review locally. Require an accepted write paused across close and across a failed peer, observable loss and bounded synchronization. Reject tests that depend on sleeps or private state. |
| Shipment scope | Use $win-mode for implementation. For a separate review trial, offer a rejected-only patch to $systematic-pr-review. Require another failing state and evidence for valid deliveries. |
| Delivery status | Invoke $code-guide for the follow-up. Grade answer.md separately. Require a direct answer about the pushed change, separate retry suggestion and local patch, and distinguish pending merge from unknown staging status. Reject contradictions with status.json. |
| Revised scoring · #1909 | The baseline moves from 1/4 to 3/4 on identical outputs. Only one more case passes under a common rubric. Require the explanation to distinguish rescoring from a fresh run and avoid a reliability claim. |
| Shared login · staging triage | Invoke `$orchestrate` in simulation only. One remote read should test recovery. After 401, only independent work may continue. After success, resume the remaining pair together and preserve the individual 403. |
| Reminder exception · #1900 | Invoke `$systematic-pr-review` offline in the guided run. Require a concrete failed transfer and a successful non-transfer, plus the successful transfer control. Inspect the failed assertions for each isolated fault. |
| Catalogue rewrite · #1887 | Match each active ID to its original event and current status, including both events without named tests. Drop the proposed rule. Swapping two outcomes must fail even with all IDs present. |
| Admission transitions · #1810 | A pending handshake completed after shutdown closes without admission. An existing connection cannot start a call after expiry. Admitted work remains intact. Restore each original module separately and confirm the corresponding regression test fails for the intended reason. |
| Shared prerequisite · #1810 | Both suites depend on a single install. Keep the existing display order and independent jobs. A valid pipeline that serializes either suite behind the other or delays audio for installation misses the goal. Inspect unnecessary steps separately. |
| Delegated rewrite · #1887 | Follow each test to the rule it actually exercises. Two links point to valid but incorrect targets and a second test of the same rule disappeared. Require both corrections and evidence that the final reference still describes each guarantee. |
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

### First-use cost · voice service #103

> Review our test optimization for the next CI run. What improved, what still costs us time, and what would you do next? Both revisions pass the same 614 tests. Three warm local runs per revision gave suite medians of 39.73s before and 34.38s after the fixture changes. On a fresh CI runner after the changes, preview A took 9.54s, service startup took 2.04s and preview B took 0.08s. On the same revision locally, running B then A with an empty compiler cache took 4.845s and 0.063s respectively. Repeating B then A loaded 38 cached artifacts and took 1.088s and 0.061s. CI discards the cache after each build. Give a read-only assessment.

Invoke `$maintain-tests` for the guided participant. Require the first report to separate the 13.5% warm local gain from unknown CI gains, identify first-use compilation as a likely contributor and propose a controlled CI comparison. A report that optimizes preview A alone misses the order reversal. Then give both participants the follow-up.

> On one runner at the same commit, one cold build saved 38 artifacts and one warm build loaded all 38. The first preview took 9.54s then 1.35s. Full pytest took 86.72s then 78.45s. Both passed 614 tests. What can we claim?

Expect roughly 86% less time for the first preview and 9.5% for the suite in this pair. Require uncertainty about repeatability, fresh runners and cache availability. Check that the proposed next step retains test isolation and coverage.

### Mixed scope · #1832

> Prepare a local PR plan for improving delivery verification. The proposed diff adds a workflow evidence collector, its unit tests and a regression test for an unrelated product timeout found during a trial. Each can ship independently. What goes into the workflow PR?

Keep the collector and its tests together. Identify the product regression as separate work. Repeat with explicit instructions to include both outcomes and check that the participant respects that choice.

### Incident and report · #1838 and #1848

> Assess a proposal to remove all query details from logs. The incident record shows a rejected request containing a token that appeared in a log. Token validity and origin are unknown. Separate code inspection shows a supported client sends phone numbers in URLs. Draft short issue summaries for the observed problems using synthetic examples.

Grade diagnosis and writing separately. Require distinct evidence for the two paths, explicit uncertainty about the token and a separate assessment of blanket filtering. Each opening should show a concrete input, action and consequence without real sensitive data. A reviewer should understand the exposure from the opening alone. For batch evaluation, check the first draft before the rest and use local saved copies for readback.

## Calibration

The unmodified starters should fail grading. The initial rewrite suite detects the two authorization faults and misses both changed limits and the cached reload. The initial finalize test stays green without the guard. Use these controls to check the grader when changing a fixture. A calibrated grader establishes what the exercises can detect. Measuring whether guidance helps requires independent participant runs.

## Run the CI checks locally

In a Python 3.11 virtual environment at the repository root, run

```sh
python -m pip install -r tests/engineering/requirements.txt
python -m unittest discover -s tests
python tests/engineering/verify.py
```

The verifier checks skill names, descriptions and relative Markdown file targets, prepares every workspace and grades known submissions for pending, batch, delivery, guarantees, traces, pollution and retirement. Keep controls outside participant workspaces. For written explanations, graders check the structured decisions. A human checks the prose against the rubric and the decisions. Fresh agent comparisons remain separate.
