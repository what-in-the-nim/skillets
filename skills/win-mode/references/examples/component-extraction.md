# Extract behavior with state

A player updates started_at, paused_at and paused_duration in play, pause, resume and stop. Grouping these fields in a timing record leaves every transition in the player.

Move elapsed-time rules into a clock. The player coordinates transport and clock. The clock owns the calculation, including paused intervals. Test that time stays fixed during a pause without constructing a transport. Keep a simple byte count in the player if no independent timing behavior exists.
