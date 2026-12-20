# Readability

Name the domain responsibility, using precise verbs and nouns. Read public usage in order. Organize a class by declarations, construction, observations, operations and internals, keeping related behavior close.

Use guard clauses to flatten nesting. Prefer a simple transformation inline, named intermediates or an explicit loop when conditions accumulate. Extract concepts that protect knowledge, centralize a rule or clarify a workflow. A one-line public reset can hide representation. A private helper renaming an obvious assignment adds navigation.

Separate logical steps with blank lines. Expand dense signatures. Use concise contract documentation and explain only non-obvious constraints in comments. Repeated explanations warrant reconsidering the names or structure. Preserve intentional formatting and import order. Run required checks. Use automatic formatting only when requested or required by project policy, limiting churn to the task.
