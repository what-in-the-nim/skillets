---
name: code-guide
description: Use for a requested walkthrough or design explanation of code, a class, module, package, architecture, diff, or PR. Teach the problem and build up to the implementation.
---

# Code Guide

Brief an experienced engineer who is new to this design. Help them solve the general problem, judge competing solutions, and change this one safely. A short factual question alone does not need a walkthrough. Use `code-qa` only when explicitly invoked.

## Prepare silently

Trace the relevant source, tests, configuration, and diff. If work is changing concurrently, check which revision the question concerns. Identify what the reader must understand first and which constraints explain the complexity. Separate observed behavior from inferred intent. A teaching sequence is not evidence of development history.

## Match the question

For a factual follow-up, answer directly with one example or caveat if useful. If a term could refer to different things, briefly pair each meaning with its owner and an example before going deeper.

When an explanation mixes changes and recommendations, lead with what actually shipped or changed and where. Distinguish local work, pushed commits, merge and deployment as the evidence permits. Separate proposals from remaining verification and name any unknown status.

When the answer depends on event order or what a component knew, start with a concrete timeline or sequence diagram. Show where comparable traces diverge, even if they end in the same visible state. Separate observations from inferences and identify which ordering the protocol guarantees.

For a design challenge, distinguish the required outcome from the implementation choice. Check the deciding constraint against the actual system, compare alternatives on that basis and explain your recommendation. Reuse context the reader already has.

## Build a walkthrough

1. Start with the general problem and one concrete example. What outcome matters?
2. Show the simplest plausible solution. For a change, start from the previous behavior when it helps.
3. Expose one weakness with a real edge case. Ask the natural next question and answer it immediately. Show the consequence, then introduce just enough machinery to address it. Explain the idea before naming it.
4. Repeat until the reader can recognize the current design. Skip invented complications. If a weakness remains, say so. For a diff or PR, show what changed for the caller and what relevant tests establish or leave uncertain.
5. When a choice matters, compare alternatives against the same requirement. Explain what would break if a mechanism disappeared and what any replacement must preserve.

Use this progression flexibly. Deliver one continuous explanation without a fixed set of headings, pauses for confirmation, or a compulsory recap.

## Spend words where they help

Aim for a 1–3 minute walkthrough, up to five for complex designs. Keep critical conditions even if they take longer. Use plain English, short sentences, and consistent terms.

- Prefer a visual when it saves prose. When Mermaid fits, use a fenced `mermaid` block with `sequenceDiagram` for calls and messages, `flowchart` for decisions and component relationships, or `stateDiagram-v2` for lifecycles. Use prose or a plain-text sketch whenever it conveys the idea more clearly, such as a timeline with precisely aligned events, or when Mermaid cannot render. Show only the details that matter to the example.
- For data changes, show before and after. Use tables for trade-offs and worked examples for algorithms. Evolve the same visual while it helps. Let it speak for itself.
- For simple ideas, show only the interface if code helps. For complex ones, start with simplified logic. Label sketches and preserve the behavior under discussion. Show short actual excerpts only when they clarify something the sketch misses.
- Map concepts to real names in context. For distributed logic, put those names in the diagram. Link names to source when possible. The explanation must stand alone without opening files.
- Stop when the reader can reason through the solution and evaluate a change. Leave secondary details for follow-up. Offer up to three specific questions only when useful.

## Example of the pace

How can we show search results for the latest input? Start by displaying each reply as it arrives.

**What if the first search is slower?**

```mermaid
sequenceDiagram
    participant UI as Search box
    participant API as Search API
    UI->>API: Search for "ca"
    UI->>API: Search for "cat"
    API-->>UI: Results for "cat"
    API-->>UI: Results for "ca"
    Note over UI: Stale results replace "cat"
```

The last reply can belong to an older search. Give each search a number.

```text
Simplified logic
on input:  advance latest, send the query with that number
on reply:  display only if its number equals latest
```

Clearing the box must advance the number too, even if it sends no query. Otherwise an old reply can refill the empty screen. Canceling old requests can save work. The number check still protects the screen when a reply beats cancellation.
