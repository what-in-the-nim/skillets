# Component design

Read the public operations first. Can a caller identify what the object represents, how to construct it and who owns its resources? Prefer a function or module for a simple transformation. A class earns its place through cohesive behavior, state, identity, invariants, lifecycle or substitution.

Map methods to the fields they use. Disjoint field groups, many dependencies, unrelated reasons to change, large test setups and many private helpers warrant investigation. Move behavior with the state it protects. Keep interactions between components at a consistent level. See [component extraction](examples/component-extraction.md).

Inject collaborators callers select, share, configure or own. Construct simple owned details internally. Separate complex assembly from ordinary usage. Prefer composition and use inheritance for true substitutability. See [dependency management](examples/dependency-management.md).

Group files by feature and cohesive responsibility. Keep closely related small types together. Split when independent concepts become discoverable by name. Preserve useful project layout and framework conventions. Size alone sets no threshold. Replace miscellaneous helper collections with names describing the shared concept.

Before adding dependencies, inspect existing components, commands and standard libraries for semantic fit. For specialized problems weigh maintained libraries against local implementation cost, compatibility, security, licensing and deployment impact.

For class reviews, prioritize misuse, ownership, lifecycle, races and failure safety ahead of style. Trace concrete callers and show the smallest reproducer for each material failure where possible. Group shared causes. For a redesign, explain which component now owns each invariant, what callers must do and how failure and cleanup work.
