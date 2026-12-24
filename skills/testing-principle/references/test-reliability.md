# Check that a test can fail for the right reason

## Try a plausible mistake

For a filter, seed two matching records and one excluded record. Compare returned IDs with the expected IDs, preserving multiplicity if duplicates matter. An empty result passes `all(...)` and an ignored filter can pass when every record matches.

For deletion, establish that the record is visible first if a missing record could produce the same result. For rejection, check the specific error and relevant unchanged balances, records, events, or outbound requests. Match contract fields precisely. Require exact shape when extra fields would violate the contract. Check snapshot differences before accepting them.

Prefer explicit expectations such as 80 after a 20% discount on 100. A simple relation is appropriate when the relation itself is the requirement. Avoid copying the implementation's algorithm or calling it to compute the expected result.

For risky or uncertain coverage, [challenge the verifier](verification-effectiveness.md) with an isolated fault. Respect repository coverage requirements.

## Control execution

Use virtual time for timers. For concurrency, force the relevant interleaving with events or barriers at the shared-state boundary. Use bounded timeouts for hangs. Assert each operation's public outcome and the final state. Investigate intermittent failures instead of adding sleeps or rerunning until green.

For accepted work with effects still pending, pause after acceptance. Let a competing operation finish, fail or close the resource, then resume. Check which effects must survive and whether each appears exactly once. Reverse the order when it changes the guarantee.

When permissions or resource availability change, pause a request before it takes effect, trigger the transition and resume it. Where handles survive, try a new request through an existing handle. Verify rejection leaves no unintended effects or leaked resources and ongoing work retains its promised behavior.

Inject failures at the relevant boundary, including before a request, after a side effect but before acknowledgement, or midway through a stream. Check retry bounds, cancellation, cleanup, duplicate effects, and recovery as required. A timeout alone does not prove the request had no effect.

## Reproduce suite-only failures

1. Capture the failing assertion and the test IDs in execution order on the failing worker. Record the seed, worker count, and worker assignments when applicable.
2. Run the failing case alone, then replay its worker's sequence with all selected tests sharing one process. Remove preceding cases while preserving order and the same failure. Start a fresh process for each trial and run the smallest reproducer in reverse order as a control.
3. Compare the same runs on the base and candidate under equivalent conditions. When a serial sequence reproduces the failure, trace the state it carries across cases, such as a registry, environment variable, file, or fixture. Restore that state at its owning scope and keep the assertions.
4. If the failure appears only with parallel workers, vary worker assignment while keeping test order fixed where possible. Control the suspected interleaving at the shared resource to confirm whether overlapping work is required.
5. Rerun the reproducer and the original suite configuration. Report which conditions produced the same failure and which remain unverified. A passing run with fewer workers leaves the original configuration unverified.

## Unrelated failures and expected failures

Compare the same case and failure on the base revision under equivalent conditions. Check that the current change does not worsen it. If evidence is missing, report uncertainty. Prefer leaving an unrelated failure visible and reporting the baseline separately.

A new `xfail` requires **explicit repository policy permitting it or user approval**. A blocked PR alone grants neither. Without authorization, report the failure and propose a narrowly scoped remedy.

For an authorized known defect, link a tracking issue or documented defect, mark only the affected case, keep it running with its original assertions, and report it. In pytest use `strict=True` so unexpected passes fail the suite. Use `raises` when a specific exception distinguishes the known defect. Strict mode alone cannot distinguish a new failure from the expected one. Investigate unexpected passes and remove obsolete markers.

Reserve conditional skips for genuinely inapplicable environments. Never suppress unexplained failures, current regressions, or flaky tests to make CI pass.
