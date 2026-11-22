---
name: ddd-core
description: Build a project or domain scope and one evidence-backed domain slice, then stop at explicit user gates; never implement code or choose technology.
---

# ddd-core

## Invocation

This is a user-invoked entrypoint. Run it for a new product idea, feature, or domain slice before implementation. One invocation may create or update the draft workflow ledger, but it must not write implementation code, schema, API, UI, infrastructure, or technology configuration.

Start with the [workflow state](rules/workflow-state.md) and [interaction rules](rules/interaction.md). In `human_led` mode, read the project's working agreement and the confirmed business mainline. If `business_discovery` is still open, give the explicit `$business-lab` route and stop. Reuse the project's glossary, decisions and ADRs for this slice. Apply the [discovery question rules](rules/grilling.md) when a material choice is open. Record transitions using the [canonical keywords](rules/keywords.md) and explicit user evidence.

## Process

1. **Scope intake.** If the request spans a project or an iteration, record the goal, the smallest current slice candidate, deferred capabilities, explicit non-goals, and unresolved decisions. Keep future capabilities in the deferred register. Do not turn them into implementation tasks in this invocation.
2. **Discovery interview.** Start from the confirmed mainline, current conversation and existing decision register. Call `grilling` only for a material unresolved choice that affects this slice. Draft from the available answers. Preserve explicit choices as `user_decision`, suggestions as `agent_recommendation`, and unresolved items as `pending`.
3. **Domain understanding.** Extract only evidence-backed facts, roles, commands, rules, states, events, external actions, boundaries, and the evidence boundary. Mark each item as `confirmed`, `inferred`, `assumption`, or `pending` and record its source or missing evidence. An inference cannot become a rule or glossary term until the user confirms it.
4. **Domain design.** Draft the technology-neutral design and 2–4 acceptance scenarios from the confirmed mainline and available decisions. Keep unresolved rules and alternatives visible as `pending`. For a performance-sensitive behavior, capture workload, ordering, consistency, latency, throughput and resource constraints. Database-specific choices belong to `$performance-loop` after profile selection. Distinguish domain terms from display terms.
5. **Design gate.** Map each active context to its owning module, allowed dependencies and caller-owned ports in [the slice design](rules/codebase-design.md). Show one real call path. If ownership is open, show the consequence and resolve it with the user. Once the material choices are settled and recorded, request one confirmation for the rules and structure together.
6. **Slice gate.** After a separate explicit design confirmation, name the available slice candidates and ask exactly one question for approval of one named slice. A combined message such as “确认并实现” does not satisfy both gates.
7. **Handoff and stop.** After a separate slice approval, persist the exact `active_slice` and stop. Tell the user to invoke `$adapter-kit` only if technology components must be selected or checked; for a persistence-sensitive slice, invoke `$performance-loop` after the application components and before `$delivery-loop`. Never invoke either skill from ddd-core.

## State transitions handled here

- `new` or missing ledger -> create a scope draft and enter `discovery`.
- `business_discovery: not_started` -> route to `$business-lab`; do not make up a business mainline.
- `business_discovery: confirmed` + essential user answers -> create a `draft` domain design.
- `discovery` + essential user answers -> create a `draft` domain design.
- `draft` + explicit confirmation or correction of the listed decisions -> `domain_design: confirmed`.
- `domain_design: confirmed` + separate approval naming one slice -> `slice_approval: approved` and set `active_slice`.
- Any missing, conflicting, or stale gate -> report the specific blocker and its owning action.

Persist user answers and the core workflow transitions with the bundled `workflow_gate.py`. Use the user's explicit conversational evidence. Do not silently turn an inference into `user_decision`, and do not combine `confirm-design` and `approve-slice` in one invocation.

## Output contract

Keep the full slice design and decision register in the artifact, including domain facts, actors, commands, rules, states, events, external actions, evidence, performance constraints, 2-4 acceptance scenarios and deferred work. Include the context map, package layout, allowed calls and port/adapter ownership. In chat show the current draft or change, its material choices and the next explicit action. Show the full decision tree on request.

## Hard stops

- Do not invoke another skill automatically. When a precondition belongs to another entrypoint, state the exact explicit next route and stop; the user must invoke that entrypoint separately.
- Do not present an AI-completed design before essential discovery is answered. Keep unconfirmed parts visibly pending and ask only about a choice that blocks the current design.
- In `human_led` mode, do not present an AI-authored business model as a finished design. Use the user-authored case after `confirm-mainline`. If business discovery is unfinished, give the explicit `$business-lab` route and stop.
- Do not silently resolve ambiguity, choose a default, or convert an assumption into a domain rule. A design with no user-owned decisions is incomplete.
- Do not select a database, cache, storage provider, framework, API shape, table, schema, UI, or deployment arrangement in the domain-design path.
- Do not implement a future capability because it is plausible or technically convenient. Record it as deferred and surface any technology-neutral compatibility constraint that the current slice must preserve.
- Do not widen the active slice, start a second slice, or continue after the handoff.

## Canonical rules

- [Skill contract](rules/skill-contract.md) (`ddd.skill-contract`)
- [Scope and future-capability rules](rules/scope.md) (`ddd.scope`)
- [Human-led business investigation](../business-lab/SKILL.md) (`business-lab`)
- [Domain language layer](../domain-modeling/SKILL.md) (`domain-modeling`)
- [Workflow state](rules/workflow-state.md) (`ddd.workflow-state`)
- [Canonical workflow keywords](rules/keywords.md) (`ddd.keywords`)
- [Discovery interview](rules/grilling.md) (`ddd.grilling`)
- [Codebase design vocabulary](rules/codebase-design.md) (`ddd.codebase-design`)
- [Domain model](rules/domain-model.md) (`ddd.domain-model`)
- [Evidence](rules/evidence.md) (`ddd.evidence`)
- [Interaction and gates](rules/interaction.md) (`ddd.interaction`)
- [Gated lifecycle](rules/lifecycle.md) (`ddd.lifecycle`)
