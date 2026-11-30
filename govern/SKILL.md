---
name: govern
description: Audit and clean up repository bloat—hunt AI-generated junk files, delete obsolete docs (rely on Git history, no archive folders), fix doc-to-code drift, and tighten AGENTS.md.
---

# Govern

Keep the repository lean so neither humans nor agents wade through dead docs or AI-generated clutter.

## Iron Laws

- **Git Is the Archive**: Never create `docs/archive/` folders. Obsolete plans, completed slice docs, and superseded specs should be deleted—Git history preserves them.
- **Plan Before Deleting**: Never delete or edit files on the first pass. Output a concrete cleanup plan and wait for explicit human approval.
- **Protect Human Scratchpad**: Never propose deleting or editing `NOTES.md` unless the human explicitly asks.

## Audit Checklist

1. **Hunt AI Junk**: Scan for unrequested summary files (`*_SUMMARY.md`, `*_REPORT.md`, `WALKTHROUGH.md`), duplicate/versioned plans (`*_v2.md`), stray temp scripts, and dead scratch files.
2. **Delete Obsolete Docs**: Flag completed slice specs, merged migration notes, or empty doc stubs for deletion.
3. **Drift & Conflict Check**: Compare `AGENTS.md`, `docs/domain.md`, `docs/skeleton.md`, ADRs, and key configs against each other and actual code. Flag stale claims, contradictory rules, duplicated definitions, and inconsistent terminology.
4. **Enforce Single Source of Truth**: For every conflict or duplication, propose one canonical owner file (domain rules → `docs/domain.md`, stack/layout → `docs/skeleton.md`, workflow gates → `AGENTS.md`) and replace copies elsewhere with a one-line pointer. Flag ambiguous ownership for human decision.
5. **Tighten Rules**: Apply `writing-for-agents` principles—merge duplicate constraints, remove bloat, and keep `AGENTS.md` concise (target ≤ 100 lines).
6. **Optional `NOTES.md` Pruning (Explicit Request Only)**: Only when the human explicitly asks to tidy `NOTES.md`, propose a cleanup plan to keep it ≤ 80 lines: remove completed `[x]` todos, drop settled decisions already enforced in code, or promote durable architectural decisions into `docs/domain.md` / `docs/adr/`. Never edit `NOTES.md` without explicit approval of the proposed diff.

## Output Format

Present a concise table grouped by action (`Delete` / `Update` / `Keep`) with exact file paths and a one-line reason for each item. Stop and wait for human approval before executing any `rm` or edits.
