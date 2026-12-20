# Diagnose an escaped defect

State the intended behavior using the requirement, callers, and observable failure. Find the responsible code. Search the suite by behavior, route, error, and consumer as well as symbol. Inspect collected cases, fixtures, CI selection, skips, and expected failures. Run the closest existing test against the defect.

## Choose the smallest repair that closes each gap

| Evidence | Repair |
|---|---|
| Same action and assertion, missing input | Extend the existing table with a named boundary case |
| Test reaches the bug and still passes | Strengthen its expectation or establish the missing precondition |
| Mock bypasses the faulty decision | Restore the production path and control only the external boundary |
| Distinct outcome or setup | Add a behavior-named case to the nearest group |
| Components pass in isolation but their caller misuses them | Exercise the composition through its public interface |
| No coverage at the responsible boundary | Locate the matching module or create one in the established layout |
| Existing test fails correctly | Investigate discovery, CI filters, environment, and suppression before adding coverage |

Several rows can apply. Fix independent gaps together. Leave unrelated cleanup out. An incident number belongs in tracking history. Name tests for lasting behavior.

## Example decisions

If withdrawing exactly the balance fails, extend the [withdrawal table](examples/unit.md) with the entire-balance row. A separate incident-specific function would duplicate its setup and assertions.

If email parsing already rejects invalid input but an inverted API condition bypasses parsing, keep the parser cases. Exercise invalid input through the route and verify rejection without persistence. Verify a valid address survives a round trip too. If the route already checks only HTTP success, strengthen that case with the stored address.

## Establish causality

Claim a verified fix only after the same regression check exposes the original defect and passes after correction. Run improved coverage on the faulty implementation first. If already fixed, use an isolated pre-fix revision or reproduce the original behavior in a disposable copy. Confirm the case reached the intended behavior. Collection failures, missing imports, or unrelated setup errors do not count. Rerun the same case on the fix, then check related behavior and existing guarantees.

Record the failing and passing outcomes and their reproduction boundary. If the original failure cannot be established, run the closest useful checks and report regression verification as incomplete. For other meaningful changes prefer before-and-after comparisons when the contract permits them.

When an old test fails, check the contract first. Repair regressions in production. For an intentional change verify affected consumers before updating expectations. Replace incidental implementation checks with equivalent behavioral evidence. Investigate unclear intent. Never drop an assertion just to get a green run. Handle [unrelated failures](test-reliability.md) separately.

## Preserve the guarantee

Keep effective regression coverage for the lifetime of the specification. During migration or consolidation, confirm the replacement still exercises the original condition, observes the relevant consequence, and runs in the intended suite. Remove a case only after establishing equivalent coverage or intentional retirement of the requirement. Preserve distinct, difficult inputs as minimal sanitized fixtures in the ordinary suite.

Justify altered expectations, snapshot updates, removed cases, and relaxed tolerances against independent requirements. Compare supported consumers when behavior changes. Rewriting the implementation alone does not change its obligations.
