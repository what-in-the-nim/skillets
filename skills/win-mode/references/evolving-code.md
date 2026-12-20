# Evolving existing code

Trace callers, configuration, wrappers, subclasses and ownership. Compare reachable paths before and after, including validation, synchronization, side effects and failure behavior. Identify what made the defect possible. If another branch would compound a flawed design, restructure the affected responsibility and migrate its callers. Include entangled neighbors when partial extraction would leave the problem in place. Keep unrelated redesign separate. See [refactoring](examples/refactoring.md).

Consolidate duplicated decisions. Share a technical mechanism when its semantics are stable. Similar syntax alone can hide independent retry, permission or lifecycle policies. Migrate comparable implementations together when bounded and verifiable.

Before removing compatibility check external and dynamic consumers, persisted formats, configuration, published interfaces and mixed-version deployments. Migrate controlled consumers directly. Preserve real compatibility obligations. Remove superseded methods, options, wrappers, imports and comments caused by this change. Retain meaningful test guarantees across migrations.
