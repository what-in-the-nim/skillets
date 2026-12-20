# Challenge the verifier

For each important guarantee, identify a plausible implementation that would satisfy the assertions while breaking the requirement. Add [complementary controls](test-boundaries.md) when needed. Confirm a passing baseline on the intended artifact.

## Targeted mutation

Prefer an executed challenge for critical rules, authorization or isolation, complex algorithms, risky rewrites, uncertain assertions, and defects that escaped apparently strong tests. Reproducing the original fault can already establish sensitivity to that fault.

- Use existing mutation tooling for common operator or condition changes. Limit scope to meaningful decisions when broad mutation runs are expensive.
- For domain-specific faults, introduce a controlled substitution such as returning silence with the correct sample count. A length-only check will pass. Compare the promised content too.
- Change production behavior in isolation, keeping the tests fixed. Protect unrelated work. Confirm the intended case ran and failed for the expected reason. Discard the mutation and verify the clean baseline again.

Separate detected faults from survivors, uncovered paths, invalid mutations, timeouts, and infrastructure failures. Investigate survivors for equivalence, reachability, and relevance before strengthening coverage. A crash during collection supplies no evidence of assertion sensitivity. Treat mutation scores and line coverage as diagnostic signals.

## When the verifier deserves tests

Test reusable components whose own decisions could invalidate meaningful evidence. Supply independently known valid and invalid examples. For a signal comparator, accept identical speech and reject silence. For a stateful fake, check the transitions callers rely on against the real contract. For a delivery checker, include failed or absent checks, stale revisions, malformed input, and unexpected empty collection. Verify exit status and diagnostics.

Stop when results reduce to straightforward known answers using trusted primitives. Ordinary tests, direct assertions, and simple construction helpers rarely need dedicated tests of their own.
