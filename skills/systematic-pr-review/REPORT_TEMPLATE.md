# AI PR Review — {{verdict}}

| Review metadata | Value |
|---|---|
| PR | {{number/title}} |
| Base / reviewed head | `{{base_sha}}` / `{{head_sha}}` |
| Scope | Full PR or branch / Fix delta and listed checks |
| Report | Draft / Finalized |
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

Include every accepted finding, ordered by severity. Reconcile IDs with the adjudicated inventory. State when adjudication accepts zero findings.

{{Candidates reconciled, accepted, duplicates, rejected.}}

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

Changed files: {{reviewed}} / {{total}} reviewed, {{excluded}} excluded, {{unreviewed}} unreviewed. Reconcile against the pinned Git inventory. Missing coverage or inventory prevents a clean verdict.

<details>
<summary>Changed-file coverage</summary>

| Path | Status | Evidence or reason |
|---|---|---|
| {{path}} | REVIEWED / EXCLUDED / UNREVIEWED | {{evidence or reason}} |

</details>

Applicable obligations examined: {{PASS + FAIL}} / {{PASS + FAIL + UNVERIFIED}}. NA excluded. This is obligation coverage, not proof of correctness.

For lifecycle changes, summarize each invariant's state and transition coverage with obligation IDs.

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

Keep this section in the local report. Omit it from PR comments and formal reviews.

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

Use `Fix verdict` for fix-only verification. Reuse the PR's comment marker across review scopes.

**{{CHANGES_REQUIRED / NO_BLOCKING_FINDINGS / INCOMPLETE}}**

{{Required fixes, unverified obligations, failed checks, required human approval, or rationale for no blocking findings. No blocking findings is not a guarantee of correctness.}}

<!-- systematic-pr-review: {{pr_identifier}} -->
