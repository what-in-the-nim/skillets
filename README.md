# Skillets

Personal, reusable skills for agentic coding.

## Skills

- [`code-principle`](skills/code-principle/SKILL.md) — surgical coding defaults for formatting, documentation, composition, comments, and scope.
- [`code-guide`](skills/code-guide/SKILL.md) — iterative, source-grounded explanations of code, diffs, PR changes, classes, modules, and packages.
- [`code-qa`](skills/code-qa/SKILL.md) — concise, source-grounded guidance through code created or changed in the current task.
- [`class-design`](skills/class-design/SKILL.md) — principles for cohesive, minimal, invariant-preserving, and lifecycle-safe classes.
- [`testing-principle`](skills/testing-principle/SKILL.md) — pytest guidance for realistic collaborators, test organization, fixtures, parametrization, and assertions.
- [`maintain-tests`](skills/maintain-tests/SKILL.md) — audit suite health with `$maintain-tests orchestrator` or apply and verify cost reductions with `$maintain-tests optimize orchestrator`.
- [`pytest-skill`](skills/pytest-skill/SKILL.md) — pytest examples and reference material for fixtures, parametrization, markers, mocking, and configuration.
- [`gitea`](skills/gitea/SKILL.md) — model-invoked Gitea operations through the `tea` CLI.
- [`systematic-pr-review`](skills/systematic-pr-review/SKILL.md) — user-invoked PR and branch review with evidence tracking and fix verification. Invoke as `$systematic-pr-review 123` for PR 123.
- [`skill-improvement`](skills/skill-improvement/SKILL.md) — user-invoked skill to record real runs, compare friction and cost, and refine the skill with a follow-up check.
- [`quick-refactor`](skills/quick-refactor/SKILL.md) — Sol proposes three choices; the user selects before detailed redesign. Python generates HTML with content-selected visualizations.

These are the canonical package names for the coding-principle, code-guide, code-qa, class-design, testing-principle, maintain-tests, pytest, quick-refactor, Gitea, systematic PR review, and skill-improvement skills.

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
