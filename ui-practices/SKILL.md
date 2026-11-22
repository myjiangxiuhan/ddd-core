---
name: ui-practices
description: Collect version-pinned React, Vue, Angular, and UI-library guidance and confirm a component-first practice profile for the project.
---

# ui-practices

This user-invoked skill records which framework and component-library practices the project adopts and the evidence behind them. `$ui-architecture` uses those practices when composing a page.

## Preconditions

Read [workflow state](../ddd-core/rules/workflow-state.md), [interaction and gates](../ddd-core/rules/interaction.md), the selected technology components or explicit UI preset, the optional confirmed `.ddd/ui-system.yaml`, and [the practice schema](references/practice-schema.md). Run:

```text
python ddd-core/scripts/workflow_gate.py --state .ddd/workflow-state.json --require ui-practices
```

A non-zero result is a hard stop when the active UI slice needs this practice record. The exact framework, version, component library, and target must come from the selected profile or repository evidence. If they are missing, route back to `$adapter-kit`; do not infer them from file extensions.

Reuse the confirmed project practice record when its user evidence, selected UI components, installed versions and policies still match. On a new slice, check applicability before drafting. After a version change, inspect the relevant official guidance and show only the affected policies for review.

## Evidence collection

Collect evidence in this order:

1. **Exact versions:** package manifest, lockfile, selected component records, and existing build configuration.
2. **Framework sources:** read the official documentation for the selected framework. Use only the relevant section of [the framework matrix](references/framework-matrix.md); do not load unrelated framework guidance.
3. **Library sources:** inspect the exact component-library documentation and local usage for primitives, composition, theming, forms, data display, loading, empty, error, and accessibility states.
4. **Local precedent:** find the closest page and record its component boundaries, state owner, request seam, tests, and exceptions.
5. **User decisions:** confirm which recommendations become project practice. Preserve deviations with a reason and owner.

Do not treat a blog, search snippet, generated example, or a neighboring project's convention as an official contract. Record source URLs, versions, observed behavior, and evidence status.

## Component-first policy

For every visible or behavioral concern, evaluate in this order:

1. Existing design-system or library primitive.
2. Higher-level profile component for the page shape.
3. Existing feature/domain component with the same responsibility.
4. Framework logic primitive: React Hook, Vue composable, Angular service/signal, or a plain adapter when the concern is not visual.
5. New feature component when a stable domain responsibility or public seam requires it.
6. New shared component only after a second real consumer or a confirmed cross-feature contract exists.

A wrapper requires a named responsibility, owner, public seam, reason, evidence, and review checks. File length, personal preference, or a desire to make JSX/template code shorter is not enough. Prefer the library component for its intended interaction instead of rebuilding tables, forms, pagination, validation, overlays, or layout state.

## Framework lenses

- **React:** model a component hierarchy first, keep the minimal complete UI state, derive values instead of duplicating state, place state at the nearest common owner, and keep data flow explicit. Extract Hooks for reusable stateful logic; do not create a visual wrapper for logic alone.
- **Vue:** declare props and emitted events explicitly, use slots for controlled content composition, use Composition API composables for reusable stateful logic, clean up side effects, and avoid mixins for new code. Use a component when visual layout and logic travel together.
- **Angular:** prefer the version-supported standalone component model for new work, expose a narrow input/output or signal contract, keep presentation components focused, keep non-visual logic in services or focused helpers, and avoid complex template logic. Use the official CLI generator/profile contract instead of inventing files.

Use the selected versions and confirmed policies to apply this order. If new guidance changes an adopted practice, show the consequence to the user.

## Process

1. Check the existing practice record, the selected profile and installed versions. Return the record when its scope, decisions and evidence still apply.
2. For new or changed practices, inspect the UI system, relevant code and official sources. Draft the changes to component order, state ownership, accessibility, testing or deviations, with source evidence.
3. Present a question only for a material policy choice the available evidence leaves open.
4. Show new or revised practices together. Record explicit acceptance of the displayed draft with its user evidence.
5. Tell the user to invoke `$ui-system` if the project UI system is not confirmed; otherwise `$ui-architecture` is the next explicit action. Never invoke another skill automatically.

## Output contract

Keep the evidence table, adopted practice profile, component order, framework rules, library candidates, local precedents and deviations in `.ddd/ui-practices.yaml`. Label material items as `user_decision`, `agent_recommendation`, `agent_inference`, or `pending`. Return the record path and status, what changed or why it applies, and any decision the user needs to make.

## Hard stops

- Do not write components, styles, tests, package changes, generator output, or page plans.
- Do not choose a framework, component library, state library, CSS strategy, or folder layout; use the selected profile and explicit user decision.
- Do not turn a framework recommendation into a product requirement or domain term.
- Do not claim “best practice” without an exact source, version boundary, or local evidence.
- Do not force React, Vue, and Angular into one identical implementation pattern; share the component-first intent and keep the framework mechanism explicit.
- Do not call `$ui-system`, `$ui-architecture`, `$scaffold-kit`, `$delivery-loop`, or `$code-review` automatically.

## Canonical rules

- [Practice schema](references/practice-schema.md) (`ui-practices.schema`)
- [Framework matrix](references/framework-matrix.md) (`ui-practices.framework-matrix`)
- [Workflow state](../ddd-core/rules/workflow-state.md) (`ddd.workflow-state`)
- [Interaction and gates](../ddd-core/rules/interaction.md) (`ddd.interaction`)
