# Make the scenario readable

## Organize by behavior

Preserve useful project conventions and existing layout. In a new Python suite mirror source modules under `tests/unit` and group integration and end-to-end tests by boundary or journey. Confirm collection by case, group, and file where supported.

Read collected names together. Prefer an active statement such as `TestWithdrawal::test_rejects_amount_exceeding_balance`. Group by capability or business behavior. Group by condition when it produces several distinct outcomes. Standalone tests suit isolated behavior. Keep pytest classes stateless without constructors.

Use straight-line Arrange, Act, Assert. Leave out empty sections. Separate sections with blank lines and omit section labels. Reserve comments or docstrings for a non-obvious reason. Multiple requests can express one logical action such as retrying a payment. Keep cohesive outcomes together.

Parametrize cases with common setup, action, and outcome structure. Use readable IDs for meaningful distinctions and bare values when obvious. Split cases when a flag would switch between success and failure, when setup differs materially, or when readers must decode a large table. Let the runner report independent cases individually.

## Decide what readers need to see

- Show values that explain the outcome. Use simple arithmetic, representative text, and realistic defaults for incidental fields. Avoid arbitrary randomness. Name identifiers explicitly, such as `sender_id`.
- Prefer pure helpers for construction. Use factory fixtures for variants requiring managed resources, configuration, or cleanup. Start locally and promote shared fixtures to the nearest common scope.
- Keep mutable state per test. Share expensive setup at class or module scope only with reliable isolation. Session resources must be immutable or reliably reset, including after failures.
- At roughly five repetitions, review construction and shared assumptions for extraction. Keep `sender = make_account(balance=100)` and `receiver = make_account(balance=0)` visible even across many cases. A pair helper hiding balances makes the reader reconstruct the scenario.
- Prefer visible prerequisites such as creating and paying for an order before refunding it. Group longer workflows into named operations at integration boundaries. E2E helpers can cover entire prerequisite journeys. Keep the action being tested visible.
- Extract repeated response-format checks into helpers such as `assert_validation_error(response, field="amount")`. Keep contract values at the call site and failures diagnostic. Two direct balance assertions usually read better than another helper.

Around 20–30 lines, reread the test. Can a reader identify the condition, action, consequence, and reason? Extract distracting mechanics or split unrelated responsibilities. Length alone never requires extraction.
