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
- Finalize the report before an authorized write. Rerun `lookup`, then pass fresh refs to `preflight --bundle BUNDLE --current-pr-head HEAD_SHA --current-pr-base BASE_BRANCH --current-pr-base-sha BASE_SHA`. Re-evaluate stale evidence. Keep full PR and fix-only comments separate. Approval requires full PR coverage.
- For an authorized formal review, compare `tea whoami` on the selected remote with the PR author. Use `COMMENT` for self-review. Otherwise use the authorized event (`COMMENT`, `REQUEST_CHANGES`, or `APPROVED`). Align the body with the event and send both with `commit_id` to `POST repos/OWNER/REPO/pulls/N/reviews`. Finalize a `PENDING` review through `POST repos/OWNER/REPO/pulls/N/reviews/ID` with the same body and event. Read back the state, commit, body, and links. Report the verified result and URL.
