# Lifecycle and concurrency

List valid states, allowed transitions and outcomes on rejection, cancellation or partial failure. Represent mutually exclusive phases with a single state. Derive observations from it. Keep independent facts separate. Use guards for simple transitions, central rules when edges multiply and a dedicated lifecycle component when behavior warrants one.

Make constructed objects usable. Use a scoped resource manager or factory for fallible acquisition. Expose start and stop when meaningful to callers. Release partially acquired resources on failure. Creators normally close owned resources. Borrowers leave injected resources open unless ownership explicitly transfers.

For each task identify the supervisor, termination condition, failure propagation and who cancels and awaits it. Group tasks with shared lifetimes and failure policy. Plan how siblings finish when one returns normally. Give independent tasks explicit supervision.

When a transition changes which operations are allowed, distinguish admitted work, pending requests and new requests through existing handles. Decide which permissions survive and where to recheck the others before committing a side effect. Prefer single ownership or immutable snapshots. Synchronize the invariant across check and transition where necessary. Check for deadlock before awaiting work that needs the same lock.

Prevent new work during shutdown. Exercise repeated and concurrent cleanup, failed release, cancellation and work still using a resource. Ensure remaining cleanup runs and failures remain observable. Define what callers see after failure.
