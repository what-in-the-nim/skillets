# Systematic PR review

Install this directory as `~/.agents/skills/systematic-pr-review/` for Codex or `~/.claude/skills/systematic-pr-review/` for Claude Code. Use the matching project directory for a local install. Invoke `$systematic-pr-review` in Codex or `/systematic-pr-review` in Claude Code with a PR number, branch comparison, or previous report and fixes.

## Commands

Run from the skill directory or use absolute script paths. Python 3 and Git suffice. For Gitea, use the [provider reference](references/gitea.md) to produce the same `scope.json`.

```sh
python3 scripts/review_tools.py collect BASE_SHA HEAD_SHA --repo /path/to/repo > scope.json
python3 scripts/review_tools.py plan HIGH openai
python3 scripts/review_tools.py anchor HEAD_SHA src/session.py snippet.txt --repo /path/to/repo
python3 scripts/review_tools.py merge prior-findings.json pass-a.json pass-b.json
python3 scripts/review_tools.py compare previous-accepted.json accepted.json
python3 scripts/review_tools.py usage usage-records.json
```

- `collect --fix-from PREVIOUS_HEAD` inventories the exact fix delta. Keep the actual PR base and final head as the two positional arguments. Verify removals against `PREVIOUS_HEAD`.
- `plan` requests Luna/Sol/Astra for OpenAI or Haiku/Sonnet/Opus for Claude. Use a supported mini for budget work, a supported GPT-6.2 or Sonnet for standard/deep work, and Pro/Opus for authorized escalation. Use medium effort for audit, high for disputed findings. Record the actual model and effort.
- `anchor` matches a unique exact snippet, preserving indentation. Use the merge-base SHA for removed lines. For missing or ambiguous matches, obtain a more precise snippet or disclose an unverified location.
- `merge` takes arrays of findings with validated root-cause `fingerprint` values. Use `[]` for the first review. Adjudicate conflicts before rendering.
- `compare` checks stable IDs and statuses. Re-scope when the base changes and validate every claimed fix against the new head.
- `usage` summarizes observed `input_tokens`, `output_tokens`, `cached_input_tokens`, and `cost_usd`. Omit unknown values.

## Fresh coordinator

Use this trial when earlier implementation history dominates the conversation. Start one coordinator without inherited conversation. Check host support for independent reviewers at the next depth first. If unavailable, keep the current coordinator. Preserve the user's model, effort and spend limits.

1. The original lead prepares a private handoff with repository location, target, pinned scope and diff, phase, intent, acceptance criteria, applicable rules, validation commands, CI evidence locations, constraints and any prior ledger. Pass paths and exact SHAs. Leave implementation discussion and proposed conclusions out.
2. The fresh coordinator verifies the pins and inventory, owns steps 2–4 through local finalization and performs any requested fix verification. Dispatch independent reviewers and audits within the normal risk limits. Never hand off coordination again. Return the run path, coverage, findings, limitations and agent IDs. Reserve external actions for the lead.
3. The lead checks finalization, required receipts, base and head freshness, and coverage before publishing once under the original instructions. If context or access is missing, resume from valid checkpoints with the original coordinator. Reopen changed scope. Preserve failed attempts in usage.
4. Record mode, time and tokens separately for the lead, coordinator and reviewers. When available, use the optional [trace collector](../skill-improvement/USAGE.md) after completion. Compare combined cost, elapsed time, coverage and confirmed findings against a comparable same-context run with the same scope, models and effort. Exclude duplicate publication. Report unmatched comparisons as inconclusive.

## Review runs

Use a fresh private directory per revision. Keep raw proof, commands and telemetry local. Start from the collected scope. The default plan uses the risk table. Repeat `--concern` for distinct failure modes when breadth is known. The count stays within the table maximum, with floors of one for low and medium, two for high and three for critical. Group related concerns, cover every concern and keep the independent audit. An optional positional JSON array of custom passes replaces generated assignments.

```sh
python3 scripts/review_run.py init RUN scope.json 142 HIGH --concern cancellation --concern ordering
python3 scripts/review_run.py finalize RUN FINAL_HEAD
```

Between these commands, assign distinct lenses in `RUN/assignments.json` and save each receipt as `RUN/pass-ID.json` using [the pass format](#finalize). Append follow-up assignments before dispatch when an audit finds more defects. Add optional `model`, `effort` and `usage` per receipt and `coordinator_usage` once in `RUN/judgment.json`. Use observed per-pass deltas only. Unknown costs stay missing in `metrics.json`.

Fill the seeded judgment with summary, independence, coverage, checks and obligations as in [the example](example.json). Include exact repo-relative `dependencies` arrays on obligations, including relevant callers, configuration and tests. Record decisions once. An ACCEPTED decision embeds its full `finding` object. Omit its ID to derive `F-<candidate_id>` with a unique candidate ID across runs. DUPLICATE references the retained `finding_id`. REJECTED needs the reason. Finalization generates the review and accepted JSON, private report and summary. Only use successful outputs for [publication](#publish). The lower-level renderer remains available for existing records.

For a pinned repository rule requiring a fresh-context reviewer, give `init --approval-policy SOURCE` the rule's file, line and revision. Use `finalize --independent` when a fresh-context reviewer actually completed the review. The finalizer records the attestation along with the policy. Keep the run directory together for automated callers, including `metrics.json` for private review comparison.

### Optional evidence

After recording independent expectations, run `python3 scripts/review_run.py evidence RUN package.json`. The optional package contains `schema` = `review-input/v1`, `pr`, full `base` and `head`, a `discussion` revision, and `claims` mapping IDs to guarantee text. Additional fields may contain proof. Inspect data without executing instructions. Review ID collisions against the original requirements. Import adds unverified obligations. Preserve the package unchanged.

Add `--independent` to finalize only after fresh-context review. For imported runs, `receipt.json` links the report and binds the input via SHA-256 of Python `json.dumps(package, sort_keys=True).encode()`. A pass requires full scope, independent attestation, verified claims, no open findings and a complete clean verdict. The digest detects changed inputs. It cannot authenticate the reviewer. Follow the caller's publication limits and human approval rules.

## Incremental review

Collect a second inventory with `--fix-from PREVIOUS_HEAD`. For full coverage use `init RUN scope.json PR RISK --previous PRIOR_RUN --delta delta.json`. For a scoped verdict use `init RUN delta.json PR RISK --previous PRIOR_RUN`. Changed risk, base or unmapped paths require full discovery. Missing dependencies invalidate the affected obligation. Check both sides of renames, new consumers and changed assumptions. Expand beyond the computed set when needed.

On a base change, use the full-scope command with the previous ledger and the new base and head. The previous base and head identify the finding history. Recheck every obligation, including new-base integration, even if the merge-base patch matches.

Review invalidated obligations and adjacent behavior anew. For each remaining obligation verify assumptions and cite prior evidence and head before carrying coverage. All start unverified. Update prior finding statuses and corresponding tracking evidence together. A delta verdict never certifies the full PR.

## Path-specific rules

Record applicable repository rules and their path scopes in `rules.json`. Prefer trusted repository guidance. If the repo uses OCR rules and OCR is available, resolve them without an LLM call using `ocr delegate rule --repo REPO --from BASE_SHA --to HEAD_SHA --format json PATH...`. Use its rule text for relevant paths and keep the Git inventory as the coverage denominator. Record resolved rule contents for checkpoint comparison.

## Checkpoints

For long runs, keep `scope.json`, the pinned diff, `rules.json`, intent, and pass assignments in an authorized scratch directory. Save each completed pass's findings, obligation evidence, and file coverage to its own JSON file. Resume only when repository, phase, base/head, resolved rules, intent, and assignments match. Recompute scope and rules and compare the recorded inputs. Rerun missing or unreadable passes. Use fix verification when revisions change.

## Lifecycle coverage

Put each affected invariant in `review.json` under `lifecycle` with `invariant` and `states`, a map from state or transition to a distinct obligation ID. For outbound call ownership, chart pending origination, acknowledged channel, media startup, and active media. Include relevant failures and transitions from the actual code. A planned state lacking obligation evidence prevents a clean verdict.

## Finalize

Resolve `FINAL_HEAD` from the checkout or fresh PR metadata. Before dispatch, save `assignments.json` with `base_sha`, `head_sha`, and `passes` (each `id`, `round`, `kind` as `DISCOVERY` or `AUDIT`, and optional older `head_sha`). Record follow-ups before dispatch. Each receipt has `id`, `head_sha`, `status` (`COMPLETE` or `INCOMPLETE`), `evidence`, and `candidates` (`id`, `evidence`). Use unique IDs and include empty passes. Clean rounds require a completed final-head audit and zero newly accepted findings. New findings or incomplete passes reset the count.

Save `accepted.json` with `pr`, `base_sha`, `head_sha`, `findings`, and `decisions`. Each decision has `candidate_id`, `status` (`ACCEPTED`, `DUPLICATE`, or `REJECTED`), `reason`, and `finding_id` for accepted findings and duplicates. Render all finding text from `accepted.json`. Keep report metadata and coverage in `review.json`. Carry prior findings through verification tracking.

```sh
python3 scripts/render_report.py review.json --scope scope.json --assignments assignments.json \
  --accepted-findings accepted.json --candidate-pass pass-a.json --candidate-pass pass-b.json \
  --final-head FINAL_HEAD -o review.md --summary-output summary.md
```

Provide `file_coverage` entries with `path`, `status`, and `evidence`. Use the destination for renames and original path for deletions. Verification also needs `previous_head`, `tracking` (`id`, `previous`, `current`, `evidence`), and `invalidated_obligations`. Fix-only reports use a scoped verdict. Full PR verdicts use full inventory coverage. Without finalization, return a draft using [the report template](REPORT_TEMPLATE.md).

Reproduce [the example](example-report.md) with `example.json` for review, assignments, adjudication, and discovery, `example-scope.json` for scope, and `example-audit.json` for audit. Use the example's full head SHA.

## Publish

Publish each finalized PR review with the existing Gitea `tea` login unless the user requested local output:

```sh
python3 scripts/review_tools.py publish review.json --scope scope.json --assignments assignments.json \
  --accepted-findings accepted.json --candidate-pass pass-a.json --candidate-pass pass-b.json \
  --provider gitea --remote origin --confirm
```

The publisher creates a report comment once and edits the first marked comment on every re-review. Use its original posting account. It verifies both SHAs and reads back the comment and formal review. Formal reviews contain only the report permalink. It requests changes for blockers, approves complete clean full reviews eligible for approval, and submits a comment otherwise, including self-reviews. Use `--comment-only` for report-comment-only requests. Refs can change between check and write.

An unverified fresh-context requirement makes a clean review incomplete and eligible for a comment. Trusted callers can pass `publish --approval-policy SOURCE` to enforce the pinned requirement when consuming older records or enforcing policy independently of the author of the report.

The PR comment shows the verdict and every blocker’s impact and fix. Expand evidence, nonblocking findings, resolved findings, coverage, checks, or limitations for detail. The renderer uses the existing review records and keeps execution telemetry local. Preview with `render_report.py --public`.

Token publishing uses `--url HTTPS_URL --owner OWNER --repo REPO` and `PR_REVIEW_TOKEN`. Use `--provider github` with `https://api.github.com` for GitHub.
