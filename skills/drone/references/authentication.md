# Authentication and API access

## Credentials

The Drone CLI reads `DRONE_SERVER` and `DRONE_TOKEN`. The server is the Drone base URL; the token is a personal access token obtained from that server's user account page. Have the user configure it in the execution environment or an approved secret store, outside the repository and chat. A browser login or Gitea token alone does not establish Drone API access.

Check only whether the variables are set. Use `drone info` to verify the configured identity when supported by the installed CLI, then fetch the target build to verify repository access. Confirm that the configured server matches the resolved build server before sending credentials.

For API requests, read the token from the environment inside the HTTP client and send `Authorization: Bearer <token>` over HTTPS. Preserve HTTP status for diagnostics. Keep headers out of verbose/debug output and validate redirect destinations before forwarding credentials.

- **401:** authentication is missing or rejected. Check server and credential configuration.
- **403:** access is denied. Check the acting identity and repository permissions.
- **404:** check server, owner/repository, and build number; a private resource may also be concealed.
- **Network/TLS errors:** establish connectivity and trust; preserve TLS verification.

If credentials are unavailable, ask the user to configure Drone access securely. Alternatively, request the failed-step names and traceback excerpts from the build page. Never ask for a token to be pasted into chat.

## Read endpoints

| Evidence | Endpoint |
| --- | --- |
| Build metadata | `GET /api/repos/{owner}/{repo}/builds/{build}` |
| Step logs | `GET /api/repos/{owner}/{repo}/builds/{build}/logs/{stage}/{step}` |

Use the build's `number`, each stage's `number`, and each step's `number` from metadata. Database `id` fields are different identifiers. Log responses are arrays of records with `pos`, `out`, and `time`; retain the raw response and produce readable text in position order. Inspect installed CLI help or official documentation for list, restart, or other operations rather than guessing flags.

## Sources

- [CLI configuration](https://docs.drone.io/cli/configure/)
- [API authentication](https://docs.drone.io/api/overview/)
- [Build metadata](https://docs.drone.io/api/builds/build_info/)
- [Step logs](https://docs.drone.io/api/builds/build_logs/)
