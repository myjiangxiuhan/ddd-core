---
name: writing-for-agents
description: Write or tighten agent-facing instructions (SKILL.md, AGENTS.md, playbooks, specs) so they stay concise, unambiguous, and verifiable.
---

# Writing for Agents

Keep agent instructions short, concrete, and free of contradictions.

## Iron Laws

- **Imperative & Verifiable**: Write direct commands with concrete pass/fail criteria (paths, commands, exact formats). Cut filler, motivation essays, and vague adjectives.
- **Progressive Disclosure**: Keep top-level `SKILL.md` / `AGENTS.md` compact. Move stack defaults, long templates, or deep examples into `references/` and load them only when needed.
- **Explicit Scope & Triggers**: State when the instruction applies, what files it may touch, and what it must never touch.
- **Single Source of Truth**: Link to an existing rule instead of copy-pasting it. Never leave two files stating conflicting constraints.
- **Tighten, Don't Pile On**: When fixing a failure mode, sharpen or replace the weak rule instead of appending endless patches.

## Workflow

1. **Audit**: Flag vague wording, duplicated rules, contradictions, and context bloat.
2. **Tighten**: Rewrite into short, imperative bullets with clear boundaries.
3. **Verify**: Confirm every rule is actionable and run repo validation (e.g., `check.py` if present).
