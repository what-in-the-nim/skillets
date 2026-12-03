# AI PR Review — CHANGES_REQUIRED

| Metadata | Value |
| --- | --- |
| PR | 142 |
| Base / head | aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa / bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb |
| Scope | Full PR or branch |
| Report | Finalized |
| Phase | discovery |
| Risk | MEDIUM |
| Discovery rounds | 1/2 |
| Clean rounds | 1/1 |
| Human review | Not required by skill |
| Review incomplete | Yes |

## Executive summary

Example review of session cleanup.

| Findings | CRITICAL | HIGH | MEDIUM | LOW |
| --- | --- | --- | --- | --- |
| Open | 0 | 1 | 0 | 0 |
| Resolved | 0 | 0 | 0 | 0 |

## Actionable findings

1 candidates reconciled. 1 accepted, 0 duplicates, 0 rejected.

### [HIGH] F-001 — Duplicate cleanup

- **Location:** [session.py:42](https://gitea.example.com/team/project/src/commit/bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb/session.py#L42-L42)
- **Status:** OPEN
- **Origin:** ORIGINAL_PR
- **Blocking:** True
- **Blocking rationale:** High severity PR defect
- **Confidence:** High
- **Root cause:** Cleanup is not idempotent
- **Failure scenario:** Concurrent cancellation closes the resource twice
- **Evidence:** Both handlers call close
- **Expected behavior:** Close once
- **Recommended fix:** Make cleanup idempotent
- **Verification:** Concurrent cancellation test

## Review coverage

2/2 changed files reviewed. 0 excluded, 0 unreviewed.

<details>
<summary>Changed-file coverage</summary>

| Path | Status | Evidence or reason |
| --- | --- | --- |
| session.py | REVIEWED | Traced both cleanup callers |
| tests/test_session.py | REVIEWED | Reviewed the session cancellation tests |

</details>

1/1 applicable obligations examined. This is not proof of correctness.

<details>
<summary>Evidence ledger</summary>

| ID | Obligation | Evidence | Status |
| --- | --- | --- | --- |
| O-001 | Cleanup is idempotent | Both handlers call close | FAIL |

</details>

## Verification checks

| Check | Required | Result | Evidence |
| --- | --- | --- | --- |
| pytest | True | NOT RUN | Example only |

## Review execution and cost

<details>
<summary>Models, effort and usage</summary>

| Role / round | Actual model | Actual effort | New findings |
| --- | --- | --- | --- |
| Primary | Sol | medium | 1 |

- Independence: Sequential passes
- Usage: unavailable
- Budget exhausted: False

</details>

## Limitations

- Illustrative data only

## Merge recommendation

**CHANGES_REQUIRED**

Resolve blocking findings and failed checks.

Review remains incomplete.

<!-- systematic-pr-review: 142 -->
