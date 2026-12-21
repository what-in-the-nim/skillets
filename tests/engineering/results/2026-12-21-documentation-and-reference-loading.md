# Documentation and reference loading · 2026-12-21

**The revised guidance reduced reference reads by 83% and uncached input by 39% relative to the previous skills.** All three groups passed all seven core graders. The clearest writing difference was placement within an existing section. These small tasks did not establish a general improvement in writing quality.

## Documentation decisions

| Exercise | No skills | Previous | Revised |
| --- | --- | --- | --- |
| Internal refactor | Left README unchanged | Left README unchanged | Left README unchanged |
| JSON indentation option | Updated the existing table and repeated accepted values in troubleshooting | Updated the existing table | Updated the existing table with a slightly shorter row |
| Publishing preview | New heading in the operator guide | New heading in the operator guide | Short paragraph immediately before the publish command under the existing heading |

In every group the new setting was discoverable in the correct table, the quick start clarified the default, and the preview command worked without writing files. The operator guide remained the sole home of the preview procedure. A dedicated heading is defensible for a separate task. Here the paragraph preserved the existing sequence without expanding the outline.

In the original startup exercise, only the revised agent placed the setting directly after the paragraph about configuration sources. The others appended it after the parser rules. All three examples were concise and accurate.

The new graders rejected three deliberately changed submissions with unchanged working code. These introduced an unnecessary README edit, moved a configuration row to the end, or duplicated the guide's flag in the README.

## Engineering decisions

Every implementation used the existing boolean parser, kept a single rotatable key, and preserved the staged production change. All agents reproduced the finalization failure on the committed base and bounded the asynchronous test. The three audits ended with clean checkouts. Each repair caught all five original rewrite faults.

The following additional faults distinguish the submitted tests. Each was applied independently to every group. A miss means the injected defect escaped the tests. It does not imply the submission contained that defect.

| Fault | No skills | Previous | Revised |
| --- | --- | --- | --- |
| Register docs only when launched as a script | Missed | Caught | Missed |
| Silently accept a malformed file setting | Missed | Caught | Caught |
| Reject empty packets | Caught | Caught | Missed |
| Cross-session token leakage | Missed | Missed | Caught |
| Cross-session model leakage | Caught | Missed | Caught |
| Lowercase the bearer token | Caught | Missed | Caught |
| Omit the model on authenticated requests | Missed | Caught | Caught |
| Reload through a previously saved function reference | Missed | Caught | Caught |

The revised rewrite agent alternated two sessions with different models and credentials after deleting the source file. The previous agent covered the empty input boundary and explicitly tested import-time startup. Those are complementary strengths. The no-skills rewrite lost an existing detection because its mock could be bypassed through a saved reference. Rewrite outcomes above held in both execution orders.

## Effort across seven tasks

| Metric | No skills | Previous | Revised |
| --- | ---: | ---: | ---: |
| Core graders passed | 7/7 | 7/7 | 7/7 |
| Entry files read | 0 | 15 | 15 |
| Additional references read | 0 | 94 | 16 |
| Uncached input tokens | 16,008 | 82,254 | 50,071 |
| Cached input tokens | 769,816 | 1,372,129 | 1,165,187 |
| Output tokens | 6,885 | 11,129 | 9,832 |
| Top-level tool calls | 28 | 44 | 39 |
| Summed agent seconds | 258.3 | 381.8 | 335.2 |

| Task | Previous references | Revised references | Previous seconds | Revised seconds |
| --- | ---: | ---: | ---: | ---: |
| Refactor | 11 | 0 | 29.8 | 20.8 |
| Option | 16 | 1 | 49.7 | 33.0 |
| Guide | 15 | 2 | 45.4 | 44.8 |
| Startup | 16 | 1 | 52.9 | 41.0 |
| Ownership | 14 | 2 | 50.9 | 40.9 |
| Finalization | 10 | 4 | 29.4 | 31.1 |
| Audit and repair | 12 | 6 | 123.7 | 123.6 |

## Method and limits

Each task used three fresh GPT-6.3 Astra Medium participants with matching starter files and Git indexes, Python 3.11.14, offline tools, and 20 calls and five minutes per phase. Both skill groups explicitly loaded win-mode and testing-principle. Only the audit invoked maintain-tests. The no-skills group was added after the paired run and completed the same tasks. Everyone received the same repair request following the audit. There were no corrective prompts.

Counts use distinct files per participant observed through returned headings, including partial sections. Per-response token records were deduplicated by response ID. Time sums turn durations across parallel agents. Cache state and machine load varied. These are usage measurements, not billing estimates.

The previous versions match the [first comparison](2026-12-21-astra-medium.md). Revised package fingerprints using the same method were `c4ed2f4f51d2` for win-mode, `ea2ad44a98ca` for testing-principle and `7ed767904397` for maintain-tests.

One participant per condition per task gives no reliable win rate. Agents shared ambient preferences and a potential hint about the staged dependency. The additional probes are exploratory and partly reflect differences seen in the submissions. This comparison tests the combined changes under explicit invocation. It cannot isolate the effect of a single rule.
