---
rule_version: "2"
id: ddd.codebase-design
---

# Codebase design vocabulary

Use these words consistently when a domain slice crosses into code design:

- **Module**: anything with an interface and an implementation.
- **Interface**: everything a caller must know, including invariants, ordering, errors, configuration, and performance characteristics.
- **Depth**: how much behavior a caller gets per unit of interface it must learn.
- **Seam**: the place where behavior can be changed without editing the caller; tests observe the seam.
- **Adapter**: a concrete thing that satisfies an interface at a seam.
- **Locality**: how much behavior can be understood and changed in one place.
- **Leverage**: how much caller complexity a module removes.

For a performance-sensitive seam, its interface also states the measurable budget, workload assumptions, ordering guarantees, consistency/staleness behavior, pagination or batching semantics, timeout, and resource limits. An adapter may use database-native behavior, but it must expose the resulting semantics and evidence at the seam instead of hiding a costly fallback behind a generic interface.

Do not substitute overloaded words such as “service”, “component”, “API”, or “boundary” when the distinction matters. DDD `boundary` remains a domain-context term; `seam` is the code-design term.

Before adding a new seam, state what it makes testable, what it hides, and what it leaves outside scope. Prefer one deep seam over several shallow wrappers.

## Map the slice to code

Use one project design document, normally `.ddd/designs/<slice-id>.md`. Start with the context map. Name the owner of this command, any other context it calls, what its public contract exposes and who depends on whom. Map each participating context to a project-relative package or module. A single-context slice can have one module and zero inter-context calls. Record deferred neighbors in prose. A context may fit inside an existing crate or service.

Walk one request from its entrypoint to its result. Ask, for example, “If we change how entries are stored, which caller should stay unchanged?” Show the consequences of a context-first layout and an existing alternative when they materially differ. Record the user's choice as an answered `kind: architecture` decision in the existing register. Reuse a prior confirmed answer when it covers this slice. Module ownership, the package convention, dependency direction and the extent of ORM use belong to the user. Local naming within an agreed module belongs to implementation.

The design uses YAML front matter and one current-rule table. Use logical, technology-neutral module paths. An arrow points from importer to imported module. Identify the wiring location separately when it joins the entrypoint to a concrete adapter. Map a port to its implementing adapter only when the active use case needs that seam. An empty list of dependencies and an empty port map are valid for a self-contained module.

```markdown
---
slice_id: rename-entry
architecture:
  contexts: {File catalog: src/catalog}
  dependencies:
    - src/catalog/http -> src/catalog/application
    - src/catalog/storage -> src/catalog/application
  ports: {src/catalog/application/entry_store: src/catalog/storage}
  decisions: [catalog-ownership]
---

## Rules

| ID | Rule | Status |
| --- | --- | --- |
| R2 | Renaming an entry preserves its identity. | confirmed |

## Deferred

Sharing and its permissions remain pending. No sharing package is created.
```

Keep the real rules in this table (`## 规则` also works). Keep acceptance scenarios and rationale in the same document. During design the table may contain pending rows. Resolve them with the user or explicitly move them to deferred scope before confirmation. An existing design can acquire this front matter and table in place via `confirm-design --artifact <path>`.

During delivery follow a real call and a forbidden edge. For the example above, the HTTP handler calls the application use case, the use case accepts the entry-store port, and the storage adapter implements it. A transport import of the storage implementation or a database handle in the use-case signature violates that decision. Use the project's compiler visibility or a focused import/dependency test to demonstrate that the edge is rejected. Cite the test and the actual files/imports in verification and review.

When the project's dependency tool exports internal imports, it can pipe resolved `[caller_path, imported_path]` pairs as a JSON array to `workflow_gate.py --state .ddd/workflow-state.json --require delivery --imports -`. Include incoming and outgoing imports of the affected modules. The checker maps paths to the nearest declared module and reports the first forbidden edge. Capture this output directly from the tool. An equivalent project-native architecture test can enforce the same rule. Review checks the scope of that test and examines signatures and SQL placement in the diff.

To check the graph during `verify` itself, pipe `{"commit":"<tested-sha>","imports":[...]}` with `--imports -`. A stale graph or forbidden import stops verification. For compiler-enforced boundaries or an existing architecture test, record its command, result and protected edge in the normal verification evidence.
