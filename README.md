# Skillets

Personal, reusable skills for agentic coding.

## Skills

- [`win-mode`](skills/win-mode/SKILL.md) — Win’s production engineering defaults for implementation, debugging, refactoring and review.
- [`code-guide`](skills/code-guide/SKILL.md) — build an understanding of a design through a walkthrough of the problem, constraints, and implementation.
- [`code-qa`](skills/code-qa/SKILL.md) — invoke `$code-qa` to double-check your understanding of any code with short answers backed by evidence.
- [`testing-principle`](skills/testing-principle/SKILL.md) — behavior-focused test design, regression diagnosis, and coverage review across languages, with pytest examples.
- [`maintain-tests`](skills/maintain-tests/SKILL.md) — audit suite health with `$maintain-tests orchestrator` or apply and verify cost reductions with `$maintain-tests optimize orchestrator`.
- [`pytest-skill`](skills/pytest-skill/SKILL.md) — pytest examples and reference material for fixtures, parametrization, markers, mocking, and configuration.
- [`gitea`](skills/gitea/SKILL.md) — model-invoked Gitea operations through the `tea` CLI.
- [`drone`](skills/drone/SKILL.md) — Drone CI build inspection, failed-step evidence collection, and verification for the requested commit.
- [`systematic-pr-review`](skills/systematic-pr-review/SKILL.md) — user-invoked PR and branch review with evidence tracking and fix verification. Invoke as `$systematic-pr-review 123` for PR 123.
- [`skill-improvement`](skills/skill-improvement/SKILL.md) — user-invoked skill to record real runs, compare friction and cost, and refine the skill with a follow-up check.
- [`orchestrate`](skills/orchestrate/SKILL.md) — `win-mode` calls this skill when delegation can save context, cost or time. The lead owns decisions, coordination and acceptance. Luna High collects evidence and monitors jobs. Sol High handles implementation, integration, verification and independent review. Invoke `$orchestrate Implement this ticket` to keep the lead role active across follow-ups.
- [`quick-refactor`](skills/quick-refactor/SKILL.md) — Sol proposes three choices; the user selects before detailed redesign. Python generates HTML with content-selected visualizations.

## Production engineering defaults

`win-mode` replaces `code-principle` and `class-design`. Keep `testing-principle` for verification and add `pytest-skill` for Python syntax. The [behavioral comparisons](tests/win-mode/README.md) live outside the installed packages.

For automatic use, add this line to the applicable agent instructions after installation.

> Use the win-mode skill whenever writing, modifying, debugging, refactoring or reviewing production code.

When upgrading, update old instruction pointers and retire only obsolete installations after checking for local edits. For a selective local installation, link the desired skill directories directly under `~/.agents/skills/`. The local installer installs every package.

## Install

### With `npx skills`

Install all skills globally for Codex:

```sh
npx skills add what-in-the-nim/skillets -g
```

Install one skill by naming it with `--skill`:

```sh
npx skills add what-in-the-nim/skillets --skill code-qa -g
```

Use `--list` to inspect the available skills before installing. Omit `-g` to install all skills or the selected skill only in the current project.

### From a local clone

Clone the repository, then run the installer from the clone root:

```sh
./scripts/install-local.sh
```

The script symlinks every skill into `~/.agents/skills`. Existing installations at those
destinations must be moved or removed first.
