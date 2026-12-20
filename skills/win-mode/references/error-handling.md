# Error handling

Validate at trust boundaries and protect invariants during construction and mutation. Trust established internal guarantees until a new boundary or state change invalidates them. Use explicit rejection for observable invalid conditions. Let a parser determine whether conversion succeeds. Check domain ranges separately, including non-finite values where relevant.

Catch specific expected failures narrowly for recovery, meaningful translation or cleanup. Preserve causes. Use standard errors for ordinary invalid inputs and domain errors when consumers need distinct handling. Let unexpected failures reach their owner. Specify defaults, retries and fallbacks only from established requirements. Distinguish missing from false or zero.

Log actionable events and failures once at the responsible layer, following existing structured conventions. Include safe diagnostic context. Keep secrets and sensitive payloads out. Prefer metrics or traces for frequent operations.
