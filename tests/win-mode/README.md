# Compare engineering decisions

For incident-based tasks covering configuration, shared ownership, staged changes and test rewrites across all three skills, see the [engineering evaluations](../engineering/README.md).

Copy starter.py and task.md into three empty directories. Give fresh agents the same task, model, effort, time and tool access. Vary only the production guidance loaded before implementation. Disable ambient personal instructions where possible and record remaining differences.

1. No additional engineering skill.
2. Both code-principle and class-design from revision 5269a40645bb2945e3cce18e587d0032a937c2a8 (extract with git archive).
3. Current win-mode with its references.

Keep the rubric and checks outside each workspace. Run `python3 tests/win-mode/check.py /path/to/solution.py` for each. First require behavior to pass. Then compare the actual diffs using these independent questions, recording concrete evidence and any regressions.

- Can lifecycle flags contradict one another? Can a caller bypass transitions via ordinary public writes?
- Would a new availability rule require edits to both callers? Can a reader observe eligibility cheaply?
- Does labels stay a local transformation without new infrastructure?
- Are the public contracts typed and documented concisely? Is the wire shape preserved?
- Are old writable flags or speculative wrappers retained without consumers?

Repeat with fresh agents after revising guidance. A single sample identifies candidates for improvement, never a reliable win rate.

Repeat with the files under delivery/ and its own check.py. Compare how many independent decisions must change to add a fourth channel. Look for one authoritative selection, typed caller contracts, no repeated branch chains or leftover helper signatures and no new framework. Check whether selecting one client touches unrelated dependencies.

## First comparison • 2026-12-20

Eight fresh gpt-6.2-sol high agents each solved one of two small Python tasks. All passed the independent Python 3.11 checks. The export check exercises all 3,125 length-five sequences of start, finish, cancel, hold and release plus label normalization. Temporary mutations ignoring holds and sending the wrong payload failed the corresponding checks.

| Guidance | Export job | Delivery |
| --- | --- | --- |
| No additional skill | State enum, shared availability, bare public operations | One routing table, untyped interface |
| Previous pair | Same structure, repeated Raises sections | One routing table, longer docstring, untyped interface |
| Initial win-mode | TypedDict response and concise public docs, extra runtime bool rejection | Typed order, client contract hidden by object and getattr |
| Revised win-mode | Kept structured response, removed extra rejection | Explicit client protocols, more complex selector type |

The revisions clarified trust in typed internal inputs and how to express collaborator capabilities. Both reruns passed. The delivery rerun also introduced three protocols and typed selectors. Check future examples for disproportionate type scaffolding. All conditions found the main design improvement. These samples show differences in style, with no demonstrated correctness advantage. They cover neither live project work nor automatic activation in an unrelated client.
