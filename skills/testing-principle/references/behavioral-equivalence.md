# Establish independent expectations

Define what must agree before comparing implementations. Include observable state, messages, ordering, error codes, and side effects where relevant. Separate intended differences and verify their new semantics independently.

## Preserve behavior through change

For substantial refactors, optimizations, rewrites, or migrations, run the trusted baseline and candidate against the same representative corpus when practical. Include boundaries and prior regressions. Isolate state and external effects. For a database upgrade, start with representative existing rows and verify the resulting data and constraints.

Use exact comparisons for exact contracts. Normalize only irrelevant differences. Justify numeric tolerances from requirements or measured precision before examining failures. For audio, check format and sample count independently of waveform tolerance. Inspect mismatches before changing snapshots or thresholds.

Agreement can preserve an old bug. Keep examples and invariants grounded in requirements. A one-time migration comparison may remain disposable. Keep durable expectations in the regular suite.

## Validate complex algorithms

For small inputs, compare an optimized algorithm with a simpler independent derivation. For example, check a merged-interval availability algorithm by enumerating candidate slots and excluding each slot overlapping any booking. Derive the overlap rule directly from the specification. Include explicit adjacent and overlapping intervals to pin down endpoint semantics. Avoid a second complex implementation or sharing the production decision helper.

## Protect consumers

Compare providers against supported consumer expectations or a released contract independent of the proposed change. Exercise representative success and failure through real clients where practical. Check required fields, error codes, event order, and semantics. A schema can accept a message that arrives too late.

If both sides change, establish whether existing consumers remain supported. Verify migration or rollout requirements before accepting incompatible changes. Changing the producer and its snapshots together cannot establish compatibility with deployed consumers.
