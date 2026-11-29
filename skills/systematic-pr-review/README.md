# Installation

Copy the systematic-pr-review directory (containing SKILL.md) into the appropriate skills directory:

- Claude Code personal: ~/.claude/skills/systematic-pr-review/
- Claude Code project: .claude/skills/systematic-pr-review/
- OpenAI Codex personal: ~/.agents/skills/systematic-pr-review/
- OpenAI Codex project: .agents/skills/systematic-pr-review/

Restart or reload the client if necessary. This skill is explicitly invoked. Use `/systematic-pr-review` in Claude Code or `$systematic-pr-review` in Codex when supported. For a Gitea PR, see [Gitea intake and publication](references/gitea.md).

Example: Review this PR using systematic-pr-review. Do not fix anything until discovery is complete.

For verification: Verify the fixes using systematic-pr-review and the previous review report.

The skill is provider-neutral Markdown, not executable orchestration. It does not enforce token budgets, spawn agents, or change model settings by itself. Set the main session model to Sonnet or the standard GPT coding model at medium effort; use high for risky changes. Subagent model routing depends on client capabilities. In ordinary ChatGPT or Claude chat, attach SKILL.md as instructions; repository access and subagents depend on the environment.

## Named model profiles

SKILL.md contains explicit OpenAI Luna / Sol / Astra and Claude Haiku / Sonnet / Opus routing profiles, per-role effort, and fallback rules. These are logical aliases, not verified runtime model IDs. The host must support model and effort selection to enforce them.

## PR report template

`REPORT_TEMPLATE.md` defines the consolidated Markdown comment for discovery and remediation verification. The skill uses it automatically. Ask “Review this PR and post the consolidated report as a PR comment” to authorize posting when the host supports it. Otherwise the agent returns ready-to-post Markdown. The report tracks findings, coverage, checks, actual model/effort, convergence, and merge recommendation.

## Deterministic report renderer

Requires Python 3; no third-party packages. Copy `example.json` to `review.json`, populate it with actual evidence, then run from the skill directory:

```sh
python3 scripts/render_report.py review.json -o review.md
```

Omit `-o` to write Markdown to stdout. Invalid input exits with status 2. `example-report.md` is illustrative output. For verification add `previous_head`, `tracking` (id, previous, current, evidence), and `invalidated_obligations` (summary string). The script does not post to a PR or verify evidence; the agent retains those responsibilities.

## Review utilities (v5)

All commands use Python standard library and Git (for collect). Run from the skill directory. Redirect JSON output to files in an authorized review workspace.

```sh
python3 scripts/review_tools.py collect origin/main HEAD --repo /path/to/repo > scope.json
python3 scripts/review_tools.py plan HIGH claude > plan.json
python3 scripts/review_tools.py merge prior-findings.json reviewer-a.json reviewer-b.json > merged.json
python3 scripts/review_tools.py compare previous-review.json review.json > comparison.json
python3 scripts/review_tools.py usage usage-records.json > usage-summary.json
python3 scripts/render_report.py review.json -o review.md
```

Merge inputs are arrays of finding objects with validated `fingerprint` strings. Start with `[]` for prior findings. New findings receive stable IDs; collisions and ambiguous matches require adjudication. Usage input is an array of run objects with optional `input_tokens`, `output_tokens`, `cached_input_tokens`, `cost_usd` fields. Missing values are not estimated. Compare inputs are full review JSON objects. Neither comparison nor merge establishes semantic correctness.

Optional publishing, only with explicit authorization and a dedicated bot credential already set in `PR_REVIEW_TOKEN`:

```sh
python3 scripts/review_tools.py publish review.json --provider gitea --url https://gitea.example.com --owner team --repo project --confirm
```

For GitHub use `--provider github --url https://api.github.com`. The publisher requires full base and head SHAs, checks both immediately before writing, and updates only a matching comment owned by the authenticated account. Use a dedicated bot account. Refs can change between the check and the write. The publisher creates or updates a PR comment. For an authorized Gitea review event, follow the Gitea reference.
