# Gitea intake and publication

Run from the target repository. Use the [Gitea skill](../../gitea/SKILL.md) to resolve the remote and authenticate `tea`.

## Intake

Use `python3 <skill-dir>/scripts/gitea_review.py` for each command.

1. `lookup --number N --remote REMOTE --output PR_JSON` saves metadata and the author in scratch storage.
2. `prepare --source HEAD_REMOTE/HEAD_BRANCH --target REMOTE/BASE_BRANCH --expected-head HEAD_SHA --repo-url REPO_URL` fetches and pins both refs. Use the fork's remote for a fork head. The returned bundle contains `diff.patch` and `scope.json` for review and rendering.
3. Copy `PR_JSON` to `BUNDLE/pr.json`. Run `collect --bundle BUNDLE --number N`, then `intake --bundle BUNDLE`. Resolve ref or inventory mismatches. Retry unavailable inline history through `tea api` or disclose the gap.
4. Read prior reviews and discussion. Rebuild the bundle when either SHA changes. For fix-only verification, collect a separate `--fix-from` inventory from those pinned refs.

## Publication

- Link with `permalink --bundle BUNDLE --path FILE --snippet-file SNIPPET`. Add `--removed` for merge-base lines. The helper anchors a unique snippet and uses the fork repository for fork heads. Include the verified URL with `path:line`. Disclose ambiguous or unavailable anchors.
- Finalized PR reviews go through [the `tea` publisher](../README.md#publish). It checks live refs, edits the first report comment on re-review, and submits the formal outcome with its permalink. Re-evaluate stale evidence.
