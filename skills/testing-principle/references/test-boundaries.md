# Choose what must be real

Follow each claim through the system. A parser can be correct while a route skips validation. A queue receipt can prove admission while playback never starts. Distinguish buffering, completion, and interruption. Observe the state each receipt promises at the component that establishes it.

| Claim | Useful evidence |
|---|---|
| Domain rule | Real objects with normal, boundary, empty, and invalid variations as relevant |
| Composition | Representative success and failure through the actual caller |
| Persistence, transactions, constraints | Real target database with isolated data and independent reads |
| Transport, streaming, serialization | Real client against a controlled local server |
| User journey | Visible consequences through the application, including after refresh when persistence matters |

Avoid fixed ratios between layers. Prefer real infrastructure when setup and runtime are practical. If expensive infrastructure is incidental, use an in-memory implementation. Keep the code responsible for the outcome in the execution path.

For configuration or startup, exercise each distinct loading path from its supported entry point. Supplying an already resolved value bypasses discovery, precedence and initialization order. Check missing, valid and malformed inputs separately, plus conflicting sources where the contract defines precedence. Isolate process state when earlier initialization could mask a failure.

## Select a replacement

Replace unavailable, destructive, nondeterministic, paid, or external boundaries by default. A stub or mock can return a simple result. Use a small stateful fake for retries, buffering, completion, and failure transitions. Match relevant semantics. Assert an outgoing command alone only when issuing that command fulfills the contract. To prove interruption, establish playback started and observe that frames stop advancing.

If exercising internal logic requires extensive patching, inspect the design. Within scope, inject dependencies or extract a coherent domain responsibility when this improves production design. Avoid test-only switches and interfaces. Respect agreed public-only boundaries. Otherwise direct private tests are a last resort for critical, complex, or safety-sensitive decisions public tests cannot cover precisely. Justify the coupling briefly.

## Live providers

Use an existing opt-in or add a provider-specific switch such as `--run-live-llm` for hosted LLMs. A fixture selects deterministic responses by default. Swap only the provider in live mode. Run the same parsing, downstream logic, and meaningful shared contract in both modes. Keep provider-only guarantees in separate live cases.

Run live checks only when explicitly requested or required by project validation policy, with credentials and authorization for the cost and effects. Otherwise report live behavior as unverified.

## Rule out trivial success

When a one-sided check could pass accidentally, pair positive and negative controls in the same scenario or nearby cases. Use equally relevant documents in two tenants and verify exactly the authorized IDs. A broken search returning nothing fails too. Establish an allowed request before attributing a denial to policy. Confirm an accepted operation takes effect before checking that replay has no additional effect.

## Isolate the candidate

Separate the intended base, the proposed changes and any other local inputs that could affect the result, including staged or untracked files. When they overlap, run the focused check on the base plus only the candidate in a disposable workspace. Compare with the local result under equivalent conditions. Preserve the original checkout.

If a pass depends on an excluded change, name that prerequisite and report each result against the version exercised. If isolation is blocked, limit the claim to the tested combination. A regression test can correctly expose a product defect on the intended base.

## Bind a result to its artifact

Use isolated environments and project build rules to reject mistakes centrally. In checkout tests verify import origins. In distribution tests install and identify the freshly built package. Rebuild compiled extensions and generated clients when their inputs change. Prefer immutable image identifiers and input fingerprints over mutable tags. Identify the running process, database, configuration, and revision before accepting evidence. Reject stale or mismatched results. Add durable guards when the risk warrants them.
