# From examples to properties

Ask what must remain true over inputs, relationships, transformations, or operations. Confirm the rule against the specification or established contract. A nonnegative balance requires an account that disallows overdrafts. State when a rule applies, such as after a committed transfer, and what units, fees, or rounding it permits.

## Choose the input space

1. Keep named examples that explain ordinary behavior, boundaries, and known failures.
2. Enumerate cheap finite domains completely. For four roles and six operations, check all 24 combinations against independently approved permissions. Reading expectations from the production authorization table defeats the check.
3. For large domains, generate meaningful inputs by construction. Bound sizes and costs. Exercise invalid inputs separately when rejection is part of the contract. Prefer existing capabilities and follow dependency policy before adding a framework.
4. For history-dependent rules, generate legal operations from known preconditions, track an independent expectation, and check relevant invariants after each transition. Include rejected operations and prove state preservation. Reset the system per sequence. Sequential exploration cannot establish concurrent behavior.

Challenge each property with a shortcut. A no-op transfer conserves money. Check the actual debit and credit. A chunker emitting single bytes preserves content and respects an upper bound. Require full non-final chunks when the contract says so. See the [chunking example](examples/property-based.md) and [wallet state machine](examples/stateful.md).

## Make exploration reproducible

Use a reproducible baseline in routine checks. Keep known cases independent of generator caches. Allow larger, varying exploration in extended checks. Retain failing inputs or operation sequences, framework version, settings, and replay information. A seed alone may be insufficient after changes to the generator or dependencies.

Replay and minimize the failing case. Diagnose the missing guarantee, then [repair its existing coverage](regression-testing.md). Prefer a readable table row over a large stored capture. Use minimal sanitized fixtures for valuable waveforms, protocol sequences, or malformed files that cannot be expressed simply.
