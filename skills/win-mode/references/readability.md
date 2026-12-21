# Readability

Name the domain responsibility, using precise verbs and nouns. Read public usage in order. Organize a class by declarations, construction, observations, operations and internals, keeping related behavior close.

Use guard clauses to flatten nesting. Prefer a simple transformation inline, named intermediates or an explicit loop when conditions accumulate. Extract concepts that protect knowledge, centralize a rule or clarify a workflow. A one-line public reset can hide representation. A private helper renaming an obvious assignment adds navigation.

Separate logical steps with blank lines. Expand dense signatures. Use concise contract documentation and explain only non-obvious constraints in comments. Repeated explanations warrant reconsidering the names or structure. Preserve intentional formatting and import order. Run required checks. Use automatic formatting only when requested or required by project policy, limiting churn to the task.

## Project documentation

Follow the reader's task. Unless requested or required, leave accurate instructions alone after an internal refactor or a fix that restores documented behavior. Keep one-off investigation results in the work report.

| Reader needs to | Update first |
| --- | --- |
| Get started or find a guide | The README's existing setup steps or navigation |
| Choose a setting or call an API | The configuration reference, maintained example or API contract |
| Operate or recover a service | The relevant procedure in the runbook |
| Understand a lasting design trade-off | The existing architecture guide or decision record |

Scan the heading outline, links and neighboring entries before writing. Edit the matching row, paragraph or step in place. Match its vocabulary and level of detail. If a linked guide already owns the procedure, keep the detail there. Add a link only if readers lack a route to it. Create a section only for a distinct task that has no natural home.

Read the result in context. Can the reader find the change where they need it, act on it and continue without encountering stale or repeated advice? Verify changed commands, defaults and links against the implementation.
