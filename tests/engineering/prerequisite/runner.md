# Runner

Jobs are listed in display order. Each job needs a unique name. Dependencies in needs must refer to earlier jobs. Independent jobs may run concurrently. Each job runs its commands sequentially. A failed command prevents its dependents from starting.

All jobs share the workspace. The runner executes these literal commands.

| Command | Effect |
| --- | --- |
| checkout | Populate the workspace before any other command |
| install-node | Install shared Node dependencies once per build |
| test-orchestrator | Run the Python suite |
| test-bridge | Run the bridge suite with installed Node dependencies |
| test-interop | Run the Python and Node interoperability check with installed Node dependencies |
| test-audio | Run the audio suite |
