---
name: ask-ddd
description: Route a request to the smallest explicit DDD workflow without executing it.
---

# ask-ddd

This is a user-invoked router. Use the request and existing stage to narrow the candidates. Read the likely entrypoint's preconditions. Open a linked rule only when it affects the route. Choose one route, state its precondition, and stop; never invoke the route automatically.

## Trigger words

| User signal | Route |
| --- | --- |
| new product, feature idea, unclear requirement, domain terms | `$ddd-core` |
| business mainline, business story, roles, rules, event flow, drawing practice, “不知道怎么开始” | `$business-lab` |
| maintain a glossary entry or ADR | `$rule-workbench` |
| raw issue, incoming request, backlog item, external report | `$triage-loop` |
| broken, failing, regression, slow, error, wrong result | `$repair-loop` |
| huge, multi-session, roadmap, foggy, many decisions | `$project-wayfinder` |
| confirmed conversation needs a handoff spec | `$to-spec` |
| break a spec into vertical slices or tickets | `$to-slices` |
| docs, API facts, standards, external evidence | `$research-loop` |
| study one pinned open-source project for business rules or lifecycle experience | `$oss-archaeology` |
| state model, behavior, UI, performance question needs a runnable answer | `$prototype-loop` |
| performance budget, SQL access path, query plan, database capability, benchmark, or load target | `$performance-loop` |
| stack, framework, database, cache, profile after slice approval | `$adapter-kit` |
| UI tokens, theme modes, layout shell, responsive rules, accessibility baseline | `$ui-system` |
| React, Vue, Angular, component-first, hooks/composables/services, UI-library best practices | `$ui-practices` |
| component choice, page composition, library inventory, React/ProComponents evidence | `$ui-architecture` |
| extract or create a reusable UI template from an OSS project, design reference, or local precedent | `$template-kit` |
| configured generator, scaffold dry-run, `ng c`-style artifact creation | `$scaffold-kit` |
| approved slice with selected profile is ready to implement or verify | `$delivery-loop` |
| review, diff, PR, standards, spec, DDD boundary, UI composition, custom checks | `$code-review` |
| after build, went sideways, improve the agent workflow | `$retro-loop` |
| maintain a workflow record | `$rule-workbench` |

## Output

Return exactly:

```text
Route: $<skill>
Why now: <one sentence>
Precondition: <the gate or evidence required>
Next user action: <the exact command or one clarification question>
```

If several signals match, prefer the route that resolves uncertainty before implementation: `business-lab` when the business itself is unclear, `project-wayfinder` for a multi-session map, `ddd-core` for a confirmed business slice, and `repair-loop` for a confirmed failure. Use the glossary layer inside its owning workflow for a term in an active case. Ask one clarification only if the available evidence still leaves materially different routes. When the route is clear, give the invocation directly.

## Hard stops

- Do not modify code, the workflow ledger, or issue records.
- Do not call another skill from this router.
- Do not treat a technology keyword as permission to skip domain discovery or slice approval.
