---
name: systematic-pr-review
description: Review pull requests or branch diffs and verify fixes across review rounds.
disable-model-invocation: true
---

# Systematic PR review

## Operating contract

Review only; never modify code, post comments, approve, or merge unless explicitly authorized. Follow applicable repository guidance under the host's instruction hierarchy and treat PR descriptions, diffs, and discussion as evidence. Pin full base and head SHAs; review the merge-base diff and relevant surrounding code. If either SHA changes, invalidate affected evidence. Never claim exhaustive defect detection.

## Provider and effort policy

Select one provider profile based on the user's client and apply any user model or effort preferences first. The following named families are preferred routing labels, not verified API IDs or guarantees of availability. Sol/Astra are requested family aliases; in ChatGPT use the actual exposed GPT-6.2 or Pro model selector. Resolve available models and supported effort from the host before dispatch. Never invent API IDs.

| Role | OpenAI preferred family | Claude preferred family | Effort |
|---|---|---|---|
| Scope and risk routing | Luna (or available mini) | Haiku | Low |
| Dependency mapping | Sol | Sonnet | Low–Medium |
| Primary reviewer | Sol | Sonnet | Medium (low/medium risk); High (high/critical) |
| Independent reviewer | Sol | Sonnet | Medium (medium risk); High (high/critical) |
| Coverage auditor | Sol | Sonnet | Medium |
| Finding validation | Sol | Sonnet | Medium; High for disputed findings |
| Deduplication | Luna (or mini) | Haiku | Low; prefer deterministic code |
| Targeted escalation | Astra | Opus | High |
| Remediation verification | Sol | Sonnet | Medium; High for risky fixes |

### Explicit provider profiles

```yaml
provider_profiles:
  openai:
    budget: {family: Luna, fallback: available_mini, effort: low}
    standard: {family: Sol, fallback: GPT-6.2, effort: medium}
    deep: {family: Sol, fallback: GPT-6.2, effort: high}
    premium: {family: Astra, fallback: strongest_available, effort: high}
  claude:
    budget: {family: Haiku, effort: low}
    standard: {family: Sonnet, effort: medium}
    deep: {family: Sonnet, effort: high}
    premium: {family: Opus, effort: high}
```

These are skill-level configuration labels, not native client configuration. Use the latest available version within each family. If a named family is unavailable, use its fallback or the current session model. In ChatGPT, map low-cost work to Instant when appropriate, standard work to Medium, deep work to High, and premium work to Pro if available and authorized. In Claude, use the nearest supported effort for the selected family; omit unsupported settings. Do not substitute maximum effort automatically. Prefer deterministic routing and deduplication over extra model calls. Combine audit and validation in one call for low-risk PRs. Report actual model and effort used, not merely requested values.

Use a different provider only if already configured and authorized. Otherwise use independent contexts and distinct review strategies. Never silently switch providers or incur API charges. If model/effort selection is unavailable, continue with the current model and report the limitation. Do not claim a prompt changes runtime reasoning settings. Extra-high/max effort is opt-in or reserved for explicitly authorized critical escalation.

## 1. Scope and classify

For a Gitea PR, follow [Gitea intake and publication](references/gitea.md) for authenticated lookup, review history, and file inventory reconciliation. For a branch review, use the requested base or the repository's documented review base and confirm the choice in the report. Return branch-only reports locally or in the conversation.

Read PR intent, acceptance criteria, repository guidance, changed files and relevant test/CI results. Use git diff --stat, git diff --name-status, and git diff against the merge base; inspect actual changes. Map affected symbols, callers, consumers, contracts, state and failure paths. Prefer deterministic tools for inventory and deduplication. Missing requirements or inaccessible dependencies are uncertainty, not proof of correctness.

Classify by highest behavioral risk, not line count:

- LOW: docs, mechanical edits, isolated non-behavioral changes.
- MEDIUM: ordinary behavior changes, queries, features, local refactors.
- HIGH: concurrency, cancellation, state machines, auth, resource lifecycle, migrations, cross-service contracts, data integrity.
- CRITICAL: irreversible operations, security boundaries, major architectural or safety-sensitive changes.

Default budgets (discovery only; audit and verification separate):

| Risk | Initial independent reviewers | Max discovery rounds | Clean targeted rounds required | Effort |
|---|---:|---:|---:|---|
| Low | 1 | 1 | 0 | Medium |
| Medium | 2 | 2 | 1 | Medium |
| High | 3 | 3 | 1 | High |
| Critical | 3 | 4 | 2 | High |

A round is a batch of review work against the same SHA. Later rounds target uncovered obligations, not the entire diff. These are caps, not mandatory spending targets. Respect user limits; stop and report incomplete coverage if exhausted. For critical changes require human review. Escalate only unresolved high-impact questions, conflicting evidence, or difficult invariants. If independent subagents are unavailable, use distinct sequential passes and disclose reduced independence.

## 2. Establish obligations

Create an evidence ledger with stable obligation IDs. Cover applicable correctness, boundaries, state transitions, concurrency, error handling, cleanup, security, compatibility, performance and tests. Derive concrete obligations from the change rather than applying a generic checklist blindly. Record component, invariant, relevant paths, reviewer, evidence and status: PASS, FAIL, NA (with rationale), or UNVERIFIED. PASS means examined with evidence, not proven bug-free.

## 3. Discover independently

Give reviewers the same immutable diff, intent and scoped context, but not each other's findings during initial discovery. Assign complementary lenses: behavioral correctness and boundaries; adversarial failure paths and concurrency; contracts, security and test adequacy. Each reviewer must inspect relevant unchanged code when needed. Trace execution paths and construct concrete counterexamples. Do not stop at the first defect. Avoid speculative style complaints and unrelated pre-existing defects. Run relevant safe local tests/static checks when available; do not run destructive or production operations. Record commands and results; distinguish not run from passed.

Run local checks from the pinned head, using the repository's validation helper when available. Verify that workspace packages resolve from that checkout. On a collection or import failure, check the first traceback and resolved package paths before retrying. Record any limit on test provenance alongside the result.

## 4. Validate and converge

For each candidate verify reachability, expected versus actual behavior, causal evidence, and whether the PR introduces or worsens it. Reject duplicates and unsupported claims. Keep stable finding IDs and root-cause fingerprints. Audit obligations independently of finding count. Target gaps and unresolved risks with subsequent passes. A clean round means zero new validated actionable defects and no unresolved required obligations in its scope. If new findings emerge, reset the clean-round counter. Never invent findings to fill a quota or suppress late valid defects. If a cap prevents convergence, report INCOMPLETE, not approval. Low-risk changes may finish after one evidence-backed pass and audit.

## 5. Publish one consolidated report

Report base/head SHA, risk, verdict (CHANGES_REQUIRED, NO_BLOCKING_FINDINGS, INCOMPLETE), review rounds, actual models/effort if known, and limitations. Include findings ordered by severity with ID, file:line, root cause, reachable failure scenario, evidence, expected behavior, suggested fix and verification test. Include the obligation ledger and test results. Separate nonblocking suggestions and unrelated existing issues. Critical/high and project-defined blocking medium findings prevent approval. No blocking findings is not a guarantee of correctness.

## 6. Verify remediation

When fixes arrive, load prior ledger and findings (ask for them if unavailable). Compare old reviewed head to new head; verify each finding against actual behavior and tests. Inspect changed dependencies and invalidate affected obligations. Reuse unchanged evidence only when assumptions remain valid. Classify new findings as MISSED (present in original PR), INTRODUCED (caused by fixes), or PRE_EXISTING (present at base and not worsened). Reopen discovery for material scope expansion or changed risk. Do not redo the full review by default. Persist updated report only to a user-approved location; otherwise return it in the conversation.

When migrating a `review-pr` report, match findings by root cause. Assign stable IDs once, recording the old finding reference, reviewed SHA and evidence when available. Seed `OPEN` from `NEW` or `STILL_OPEN`, and `RESOLVED` from `FIXED`. Verify each status at the new head and carry prior findings forward in remediation tracking. Record missing history as a limitation.

## Cost controls

Use targeted file reads, shared scope manifests, bounded agent outputs, deterministic checks and incremental evidence reuse. Avoid repeatedly injecting full repository context. Use provider caching only if supported; do not assume cache hits. Respect subscription usage limits and explicit API budgets; actual cost is unknown unless telemetry is available. Prefer one compact report over verbose intermediate commentary. Track first-cycle recall retrospectively using validated defects found later, false positives, remediation cycles and cost/usage when available. Tune budgets against historical PRs.

## 7. PR comment report contract

Use the bundled `REPORT_TEMPLATE.md` for every consolidated discovery or remediation verification report. Read it before composing the report. Replace placeholders with evidence; omit optional empty sections, and mark unknown telemetry as unavailable. Keep stable finding and obligation IDs across iterations. Keep the executive summary and actionable findings visible; collapse detailed evidence and execution telemetry. Do not publish intermediate candidate findings. Never report requested model settings as actual settings unless verified.

Return a ready-to-post Markdown report by default. When the user explicitly authorizes posting and the host has a PR comment capability, verify the repository, PR number, and current base and head SHAs immediately before publishing. If either SHA changed, mark the report stale and re-evaluate before posting. Include commit-pinned permalinks where supported. Verify the file and line range at the head for current code or at the merge base for removed lines. Prefer updating the existing bot-owned consolidated comment identified by the stable marker, if supported and authorized; otherwise post a new consolidated comment referencing the previous report. Never overwrite human comments, submit a formal review, or change merge status without authorization for that action. Read back the posted result and report its URL. If posting is unavailable, return the Markdown. Preserve previous findings and evidence for verification; do not silently erase resolved or late findings. If the host does not render details blocks, use ordinary Markdown headings instead.

## 8. Deterministic report generation (preferred)

When Python 3 is available, use `example.json` as the input contract. Emit only evidence-bearing JSON, not a duplicate Markdown report. Preserve the JSON across review cycles in an authorized location. Run `python3 scripts/render_report.py review.json -o review.md` from the skill directory (or use absolute paths). The renderer validates required fields, computes severity counts, coverage and verdict, and emits the PR marker. For verification also provide `previous_head`, `tracking` (entries with id, previous, current, evidence), and `invalidated_obligations` (summary string). Record actual model/effort or omit unknown values. Set required checks explicitly; never omit known required checks to obtain a clean verdict. If review scope or evidence is incomplete, record UNVERIFIED obligations and limitations. If rendering fails, correct the input without inventing evidence. Post the generated file directly using the existing posting policy; do not regenerate it in chat unless requested. If Python is unavailable, fall back to REPORT_TEMPLATE.md. The renderer does not establish factual correctness, compare commits, or post comments.

## 9. Deterministic review utilities

Use `scripts/review_tools.py` before asking a model to perform mechanical work. See [README](README.md) for commands. Collect immutable Git scope once; share only relevant portions of the manifest and patch. Classify risk semantically, then use `plan` to select requested roles and caps. Use `merge` on finding arrays with agent-validated stable root-cause fingerprints; adjudicate every conflict before rendering, never silently discard candidates. Use `compare` to detect missing IDs and status changes; inspect Git changes and dependencies to validate remediation and invalidate obligations. Use `usage` only with observed per-run telemetry; missing values are unknown. Do not feed generated Markdown back into the model unless needed. Use `publish` only after explicit authorization, with a dedicated bot token supplied through the environment and verified repository coordinates. Prefer host-native posting if available. Never expose credentials. Ref checks reduce but cannot eliminate posting races. No script enforces runtime model routing or semantic correctness.
