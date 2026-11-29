# Systematic PR review

Install this directory as `~/.agents/skills/systematic-pr-review/` for Codex or `~/.claude/skills/systematic-pr-review/` for Claude Code. Use the matching project directory for a local install. Invoke `$systematic-pr-review` in Codex or `/systematic-pr-review` in Claude Code with a PR number, branch comparison, or previous report and fixes.

## Commands

Run from the skill directory or use absolute script paths. Python 3 and Git suffice. For Gitea, use the [provider reference](references/gitea.md) to produce the same `scope.json`.

```sh
python3 scripts/review_tools.py collect BASE_SHA HEAD_SHA --repo /path/to/repo > scope.json
python3 scripts/review_tools.py plan HIGH openai
python3 scripts/review_tools.py anchor HEAD_SHA src/session.py snippet.txt --repo /path/to/repo
python3 scripts/review_tools.py merge prior-findings.json pass-a.json pass-b.json
python3 scripts/review_tools.py compare previous-review.json review.json
python3 scripts/review_tools.py usage usage-records.json
python3 scripts/render_report.py review.json --scope scope.json --accepted-findings accepted.json -o review.md
```

- `plan` requests Luna/Sol/Astra for OpenAI or Haiku/Sonnet/Opus for Claude. Use a supported mini for budget work, a supported GPT-6.2 or Sonnet for standard/deep work, and Pro/Opus for authorized escalation. Use medium effort for audit, high for disputed findings. Record the actual model and effort.
- `anchor` matches a unique exact snippet, preserving indentation. Use the merge-base SHA for removed lines. For missing or ambiguous matches, obtain a more precise snippet or disclose an unverified location.
- `merge` takes arrays of findings with validated root-cause `fingerprint` values. Use `[]` for the first review. Adjudicate conflicts before rendering.
- `compare` checks stable IDs and statuses. Re-scope when the base changes and validate every claimed fix against the new head.
- `usage` summarizes observed `input_tokens`, `output_tokens`, `cached_input_tokens`, and `cost_usd`. Omit unknown values.

## Path-specific rules

Record applicable repository rules and their path scopes in `rules.json`. Prefer trusted repository guidance. If the repo uses OCR rules and OCR is available, resolve them without an LLM call using `ocr delegate rule --repo REPO --from BASE_SHA --to HEAD_SHA --format json PATH...`. Use its rule text for relevant paths and keep the Git inventory as the coverage denominator. Record resolved rule contents for checkpoint comparison.

## Checkpoints

For long runs, keep `scope.json`, the pinned diff, `rules.json`, intent, and pass assignments in an authorized scratch directory. Save each completed pass's findings, obligation evidence, and file coverage to its own JSON file. Resume only when repository, phase, base/head, resolved rules, intent, and assignments match. Recompute scope and rules and compare the recorded inputs. Rerun missing or unreadable passes. Use fix verification when revisions change.

## Report and publish

Reproduce [example-report.md](example-report.md) with `example.json --scope example-scope.json --accepted-findings example.json`. For live reviews, pass the Git inventory to `--scope` and the adjudicated findings to `--accepted-findings`. The latter accepts an array or an object with `findings`. Include carried findings during re-review. The renderer checks IDs, severity, status, and blocking flags. Use `[]` after adjudicating zero findings.

Provide `file_coverage` entries with `path`, `status`, and `evidence`. Use the destination path for renames and the original path for deletions. Omitted files become `UNREVIEWED`. For verification, add `previous_head`, `tracking` (`id`, `previous`, `current`, `evidence`), and `invalidated_obligations`. Without Python, reconcile both inventories manually and use [the report template](REPORT_TEMPLATE.md).

Prefer host-native posting. The optional publisher requires explicit authorization and a dedicated bot credential in `PR_REVIEW_TOKEN`.

```sh
python3 scripts/review_tools.py publish review.json --scope scope.json --accepted-findings accepted.json --provider gitea \
  --url https://gitea.example.com --owner team --repo project --confirm
```

For GitHub use `--provider github --url https://api.github.com`. The publisher checks both SHAs before writing and verifies the returned body. Refs can still change between check and write.
