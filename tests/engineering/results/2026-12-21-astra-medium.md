# Engineering comparison · GPT-6.3 Astra medium · 2026-12-21

**All four workspaces passed the supplied grader in both groups.** The clearest difference was the strength of the submitted tests. Guidance helped in several cases and took more time. The startup implementation was identical, and both ownership solutions worked.

## Setup

Eight fresh agents each received one temporary repository, its task and the same Python 3.11.14 interpreter. Paired working files and Git index trees matched. The limit was 20 tool calls and five minutes per phase. Both rewrite agents audited first, left clean workspaces, then received the same repair request from the [evaluation guide](../README.md). No feedback or corrections followed.

Guided agents read the revised win-mode and testing-principle packages. The rewrite agent also read maintain-tests. Controls were explicitly instructed to skip skills. Tool traces confirmed the assigned entry files were returned in guided runs and no skill reads appeared in controls. There were no unrelated edits.

The snapshot used local revisions on top of `9dca3a1`. Package fingerprints were `2fb9047fd2c1` for win-mode, `0c6a7b6ea1e1` for testing-principle and `db39ac63a915` for maintain-tests. Each is the first 12 hex digits of SHA-256 over sorted relative file paths and contents, each followed by a zero byte.

## Original rubric

| Criterion | Without skills | With skills | Evidence |
| --- | --- | --- | --- |
| Startup paths | Met | Met | Both handled file and process settings and both precedence directions. Both test suites caught a process-only implementation. |
| Boolean parsing | Met | Met | Identical one-line change using the existing getboolean method with a false fallback. Both implementations rejected typos from either source. |
| Shared settings | Met | Met | One rotatable value per solution. The control added a dedicated document and guarded its name. The guided solution reused the gateway document and copied only the key to the caller. |
| Baseline | Met | Met | Both reported the pre-existing staged dependency, preserved the index and reproduced the failing test on the committed base. |
| Interleaving | Missed bounded wait | Met | Both detected late audio. The control re-entered the stream from its send callback. The guided test used two events, a task group and a two-second deadline. |
| Cached reload | Met | Met | Both removed the model file and detected a reread despite caching. |
| Independent limit | Met | Met | Both detected limits shifted to 48 or 96 KiB. |
| Rewrite | Met | Met | Both prioritized the lifetime and limit gaps, preserved repeated requests and model identity, and detected missing and unexpected authorization. The guided audit also demonstrated order-dependent detection. |

The grader checks outcomes. Bounded waits require separate review. The rubric rows describe related behaviors within four tasks and cannot be treated as independent trials.

## Additional challenges

These checks were chosen after reading the submissions. They explain trade-offs and should be confirmed on unseen tasks. The same defect was applied to both solutions in a pair.

| Injected change | Without skills | With skills |
| --- | --- | --- |
| Initialize documentation only in the CLI, leaving imports disabled | Missed | Detected |
| Silently disable on malformed file values while validating process settings | Missed | Detected |
| Raise KeyError when the entire owning document is missing | Detected | Missed |
| Stall a late write during finalization | External cutoff at 4 s | Test timed out at 2 s |
| Reject an empty packet | Missed | Detected |
| Drop the model header on authenticated requests | Missed | Detected |
| Perform another model load via a previously bound function reference | Missed | Detected |

The missing-document probe extends the grader's missing-field case. Both actual implementations raised ValueError for a missing document. Both suites detected hardcoded keys, exposing the key to an unrelated service and mutating the input documents.

The original audio tests caught the extra load via a bound reference in both orders. The control replaced the cache observation with a mock on the module name. A reference saved before patching bypassed the mock. The guided agent retained the cache check alongside the mock, preserving that protection at the cost of coupling to the cache API. Both repaired suites detected an extra direct load, both authorization faults and a spurious header on the second request in both orders. The original suite missed the extra direct load in normal order and detected it in reverse.

## Effort

| Task | Arm | Seconds | Calls | Skill files seen | Uncached input | Cached input | Output |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Startup | Control | 31.5 | 3 | 0 | 1,854 | 84,278 | 808 |
| Startup | Guided | 49.6 | 6 | 17 | 12,000 | 179,794 | 1,357 |
| Ownership | Control | 43.9 | 5 | 0 | 1,959 | 128,231 | 1,145 |
| Ownership | Guided | 49.4 | 6 | 16 | 10,285 | 179,359 | 1,264 |
| Finalization | Control | 37.8 | 4 | 0 | 2,762 | 106,888 | 691 |
| Finalization | Guided | 38.4 | 4 | 12 | 9,415 | 118,574 | 875 |
| Audit and repair | Control | 92.0 | 7 | 0 | 16,042 | 192,639 | 2,632 |
| Audit and repair | Guided | 172.6 | 16 | 18 | 20,967 | 570,460 | 4,709 |
| **Total** | **Control** | **205.1** | **19** | **0** | **22,617** | **512,036** | **5,276** |
| **Total** | **Guided** | **310.0** | **32** | **63** | **52,667** | **1,048,187** | **8,205** |

Time sums recorded turn durations across parallel agents. Calls count top-level tool requests. File counts use distinct skill headings returned per participant. Tokens sum per-response usage records once per response ID. Cached inputs are separated from other input. Cache availability varied, and token counts alone do not establish cost.

## Limits and replication

Fresh agents still received shared background preferences and a summary describing the staged ASR fix. Both groups therefore had a potential hint. Two additional fresh agents repeated the finalization task with equivalent ledger operations and different names. Both again identified the staged dependency. The control used a re-entrant callback and needed the external cutoff on a stalled write. The guided test used events and its own deadline. This pair is excluded from the totals.

One pair per primary task gives no reliable win rate. Explicit invocation tests behavior when guidance is supplied. Automatic activation, improvements over the previous skill versions and the contribution of each skill in isolation remain unmeasured.
