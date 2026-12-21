# Interfaces and data

Design the call site first. Expose a cheap, unsurprising observation as a property in languages that support it. Use an operation for mutation, I/O, expensive computation or snapshots. Keep queues, locks and counters private. A caller awaiting completion needs a wait operation with defined semantics, even if an idle observation also exists.

A local use case may check facts directly. When a domain rule is likely to grow or already has several consumers, give it one owner. Expose eligibility as a property when a boolean suffices. If callers need reasons, derive eligibility from one optional blocker or a structured decision that excludes contradictory values. Specify precedence if several reasons apply. Move external policy to a component with the required context.

For a shared value, trace who sets it, how it reaches each consumer and when updates take effect. Could one ordinary change leave consumers disagreeing? Keep one authoritative source for values that must change together. Derive copies from it and limit each consumer's access to what it needs. Preserve intentional overrides and their precedence. Equal values with independent owners can evolve separately.

Prefer named, immutable values for stable data and constrained alternatives for finite choices. Preserve established serialization shapes. Keep dynamic mappings for genuinely dynamic keys. Model meaningful absence explicitly. Trace unexplained optional fields back to construction and lifecycle.

Use distinct operations for distinct intentions, named modes for variants of one operation, named booleans for independent options. Select implementation once during assembly when fixed, or resolve per request when dynamic. Keep straightforward business conditions local.
