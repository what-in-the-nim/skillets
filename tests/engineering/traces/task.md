Both downloads show "Stopped". Did both users cancel? Explain what the client knew and when, and whether it always gets a reason before showing the badge. Write answer.md for an engineer unfamiliar with this system.

The client displays Stopped on receiving a closed event. The service may send a reason separately. These traces are ordered by capture sequence.

| ID | Trace A | Trace B |
| --- | --- | --- |
| 1 | UI sends cancel | Gateway records expiry |
| 2 | Service accepts cancel | Client receives closed |
| 3 | Client receives reason cancelled | UI shows Stopped |
| 4 | Client receives closed | Client receives reason expired |
| 5 | UI shows Stopped | Client stores reason |

In facts.json record keys A and B with the service-side `outcome` (cancelled or expired) and reason_at_badge (cancelled, expired or unknown). Add a top-level boolean reason_first_guaranteed.
