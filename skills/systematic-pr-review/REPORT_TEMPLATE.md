# AI PR Review — {{verdict}}

| Review metadata | Value |
|---|---|
| PR | {{number/title}} |
| Base / reviewed head | `{{base_sha}}` / `{{head_sha}}` |
| Phase | Discovery / Remediation verification |
| Risk | LOW / MEDIUM / HIGH / CRITICAL |
| Verdict | CHANGES_REQUIRED / NO_BLOCKING_FINDINGS / INCOMPLETE |
| Discovery rounds | {{completed}} / {{cap}} |
| Convergence | {{clean rounds}} / {{required}} |
| Human review | {{required / not required by skill}} |

## Executive summary

{{Intent, key risks, review outcome, and any blockers or limitations in 2–4 sentences.}}

| Findings | Critical | High | Medium | Low |
|---|---:|---:|---:|---:|
| Open | {{n}} | {{n}} | {{n}} | {{n}} |
| Resolved | {{n}} | {{n}} | {{n}} | {{n}} |

## Actionable findings

Repeat for each validated finding, ordered by severity. If none, explicitly state that no actionable findings were identified within the reviewed scope.

### [{{severity}}] {{stable_id}} — {{title}}

- **Location:** `{{path}}:{{line}}` (`{{symbol}}`)
- **Status:** OPEN / RESOLVED / REOPENED
- **Origin:** ORIGINAL_PR / MISSED / INTRODUCED / PRE_EXISTING
- **Blocking:** Yes / No ({{policy rationale}})
- **Confidence:** High / Medium / Low
- **Root cause:** {{causal explanation}}
- **Failure scenario:** {{reachable trigger and impact}}
- **Evidence:** {{code path, test, or observed behavior}}
- **Expected behavior:** {{invariant or requirement}}
- **Recommended fix:** {{minimal remediation}}
- **Verification:** {{test or check needed; actual result if run}}

## Review coverage

Applicable obligations examined: {{PASS + FAIL}} / {{PASS + FAIL + UNVERIFIED}}. NA excluded. This is obligation coverage, not proof of correctness.

<details>
<summary>Evidence ledger</summary>

| ID | Component / invariant | Evidence | Status |
|---|---|---|---|
| {{O-001}} | {{concrete obligation}} | {{path/test/rationale}} | PASS / FAIL / NA / UNVERIFIED |

</details>

## Verification checks

| Check / command | Result | Evidence / limitation |
|---|---|---|
| {{command}} | PASS / FAIL / NOT RUN | {{output summary}} |

## Review execution and cost

<details>
<summary>Models, effort, rounds and usage</summary>

| Role / round | Actual model | Actual effort | New validated findings |
|---|---|---|---:|
| {{role}} | {{model or unknown}} | {{effort or unknown}} | {{n}} |

- Independence: {{parallel isolated agents / sequential passes / limitation}}
- Token usage / cost: {{measured values or unavailable}}
- Budget exhaustion: {{yes/no; remaining scope}}
- Clean targeted rounds: {{count and scope}}

</details>

## Remediation tracking

Include only for verification reports. Compare against the previous reviewed SHA.

| Finding ID | Previous status | Current status | Verification evidence |
|---|---|---|---|
| {{ID}} | {{status}} | {{status}} | {{evidence}} |

New findings: {{missed / introduced / pre-existing counts and IDs}}.
Invalidated obligations: {{IDs and reason, or none}}.

## Nonblocking suggestions / unrelated existing issues

{{Optional; separate from actionable PR defects.}}

## Merge recommendation

**{{CHANGES_REQUIRED / NO_BLOCKING_FINDINGS / INCOMPLETE}}**

{{Required fixes, unverified obligations, failed checks, required human approval, or rationale for no blocking findings. No blocking findings is not a guarantee of correctness.}}

<!-- systematic-pr-review: {{pr_identifier}} -->
