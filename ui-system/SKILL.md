---
name: ui-system
description: Define and confirm a project UI system for design tokens, themes, responsive layout, accessibility, and visual states before page composition.
---

# ui-system

This user-invoked skill owns the project's tokens, theme modes, layout primitives, responsive behavior and accessibility baselines. It produces a UI system that `$ui-architecture` can use when composing a page.

## Preconditions

Read [workflow state](../ddd-core/rules/workflow-state.md), [interaction and gates](../ddd-core/rules/interaction.md), and [the system schema](references/system-schema.md). Run:

```text
python ddd-core/scripts/workflow_gate.py --state .ddd/workflow-state.json --require ui-system
```

A non-zero result stops work on a foundation needed for the active UI slice. Keep the system technology-neutral while its decisions are independent of a library. Bind a profile and its version only when the contract includes a framework-specific mapping.

Reuse a confirmed project UI system with user evidence when its scope and material choices still apply. A technology-neutral system can carry its tokens and layout across slices. Check any profile-specific mapping against the selected stack. If something changes, show the change for review.

## Evidence collection

Collect the smallest useful evidence set in this order:

1. **Project inventory:** existing CSS variables, token files, theme providers, layout shells, breakpoints, typography, accessibility checks, and visual regression tests.
2. **Primary sources:** when a profile exists, use the selected framework and component library's current theming, layout, styling, and accessibility documentation; otherwise use the [design-token source list](references/system-schema.md) for the technology-neutral token contract and leave implementation mapping pending.
3. **Local precedent:** record the closest existing shell, page template, theme switch, and responsive rule. Existing code is evidence of convention, not automatic approval.
4. **User decisions.** Use confirmed visual direction, themes, density, layout, responsive rules and accessibility decisions from the project. Label proposals separately.

Do not copy a library's default palette or layout as the project's design system. Record the source URL, exact package version, observed capability, and why it fits or does not fit.

## System contract

Design the system in five layers:

1. **Primitive tokens:** color, typography, spacing, sizing, radius, border, elevation, motion, breakpoint, and z-index scales. Values are decisions or evidence, never invented implementation defaults.
2. **Semantic tokens:** roles such as surface, text, border, action, focus, success, warning, and danger. Components consume semantic roles rather than raw palette values.
3. **Themes:** named modes such as light, dark, high-contrast, or brand variants. Specify selection, persistence, system preference, fallback, contrast, and which semantic roles may change.
4. **Layout system:** application shell, navigation regions, page container, content columns, spacing rhythm, density, breakpoints, and responsive transformations. A layout primitive owns structure; a feature component owns its business surface.
5. **Quality baseline:** keyboard access, visible focus, contrast, reduced motion, text scaling, touch targets, overflow, loading, empty, error, and disabled states.

Use a technology-neutral record first. Map it to CSS variables, design-token JSON, a theme provider, CSS-in-JS, Vue CSS variables, or Angular styling only after the selected profile and user decisions make that mapping explicit.

## Process

1. Check the project record, its evidence and the requested scope against the selected profile and repository inventory. If the confirmed system still fits, cite it and finish.
2. For a new or changed system, consult the relevant primary sources. Draft the token, theme, layout, responsiveness and accessibility changes with their sources and unresolved choices.
3. Show what the existing rules already settle. Ask only if an unresolved design choice blocks the current outcome.
4. Show the draft now. Record explicit acceptance of the displayed material choices in the record itself. A correction updates the draft for review.
5. Name the next missing entrypoint if needed. With a selected profile, compatible confirmed practices and a UI system, the next explicit action is `$ui-architecture`.

## Output contract

Keep the evidence table, token layers, theme modes, layout map, responsive rules and accessibility baseline in `.ddd/ui-system.yaml`. Mark material items as `user_decision`, `agent_recommendation`, `agent_inference`, or `pending`. Return the record path and status, what changed or why it applies, and any decision the user needs to make.

## Hard stops

- Do not write CSS, theme providers, tokens, components, templates, tests, or package changes.
- Do not select React, Vue, Angular, a component library, or a CSS strategy. A profile can be mapped later by `$adapter-kit` and `$ui-practices`.
- Do not invent color values, breakpoints, spacing scales, or brand rules because a common design system uses them.
- Do not make a page-specific exception part of the project system. Record it as a page decision in `$ui-architecture`.
- Do not turn accessibility or responsive recommendations into product requirements without the user's confirmation; keep them labeled.
- Do not call `$ui-practices`, `$ui-architecture`, `$scaffold-kit`, `$delivery-loop`, or `$code-review` automatically.

## Canonical rules

- [System schema](references/system-schema.md) (`ui-system.schema`)
- [Workflow state](../ddd-core/rules/workflow-state.md) (`ddd.workflow-state`)
- [Interaction and gates](../ddd-core/rules/interaction.md) (`ddd.interaction`)
- [Scope and future-capability rules](../ddd-core/rules/scope.md) (`ddd.scope`)
