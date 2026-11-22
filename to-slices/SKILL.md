---
name: to-slices
description: Break a confirmed spec into vertical, demonstrable slices with explicit blocking edges and user-approved granularity.
---

# to-slices

This is a user-invoked planning step. A slice is a complete path through the needed layers that can be demonstrated or verified on its own. It is not a list of horizontal tasks.

## Process

1. Read the confirmed spec, `.ddd/GLOSSARY.md` or `.ddd/GLOSSARY-MAP.md`, ADRs, and current repository state. Preserve canonical business terms in slice names and acceptance criteria; route terminology conflicts to `$domain-modeling`.
2. Draft tracer-bullet slices. For each one show a name, the end-to-end behavior it delivers, acceptance criteria, performance-sensitive workload or budget constraints when applicable, and `blocked_by` edges. Put schema/index/query-plan groundwork before the slice that needs it, but keep database-specific implementation inside the approved technology/performance profile.
3. Keep each slice small enough for one fresh context. Sequence a wide mechanical refactor as expand, migrate batches, then contract.
4. Present the numbered breakdown with its blocking edges. A new or revised breakdown needs explicit approval. When resuming an approved plan with the same scope and dependencies, report its current frontier.
5. Save one record per slice under `.ddd/slices/` when no issue tracker is configured. Number blockers first and mark approved slices `ready-for-agent`.
6. Stop. Implement only an approved frontier slice through a later explicit workflow.

## Hard stops

- Do not implement, publish, or close parent work while drafting slices.
- Do not hide a dependency in prose or use a bare issue number instead of a name in user-facing text.
- Do not invoke `$delivery-loop` automatically.
