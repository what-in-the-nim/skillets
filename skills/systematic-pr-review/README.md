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

The PR comment shows the verdict and every blocker’s impact and fix. Expand evidence, nonblocking findings, resolved findings, coverage, checks, or limitations for detail. The renderer uses the existing review records and keeps execution telemetry local. Preview with `render_report.py --public`.

Token publishing uses `--url HTTPS_URL --owner OWNER --repo REPO` and `PR_REVIEW_TOKEN`. Use `--provider github` with `https://api.github.com` for GitHub.
