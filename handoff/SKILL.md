---
name: handoff
description: Produce a compact, self-contained session handoff summary so a fresh agent session can resume immediately without losing context or repeating work.
---

# Handoff

Prepare a clean handoff snapshot before ending or resetting the current session.

## Iron Laws

- **No Code Edits**: Never modify source code, tests, or configs during handoff.
- **Facts Only**: Ground every status claim in actual repo state (`git status`, `git diff --stat`, last test/check output)—never guess.
- **Actionable & Compact**: Keep it under 40 lines so the next session starts with a clean context window.

## Mode 1: Session Handoff (Same Tool/Model)

Write the handoff directly in chat (and optionally save to `docs/handoff.md` if the user asks), containing:

1. **Current Goal & Active Slice**: What we are building and which slice/task is active.
2. **Verified State**: Branch, uncommitted changes, and exact pass/fail status of the latest tests or checks.
3. **Decisions & Traps**: Key constraints agreed upon in this session and dead-ends already ruled out.
4. **Exact Next Step**: The single concrete first action (file path or command) the next session should execute.

## Mode 2: Cross-Agent Task Brief (Planning → Execution)

Use when handing off a single approved micro-task to a different AI tool/model that has no prior chat history or skill context. Output a self-contained, copy-paste-ready brief in ≤ 40 lines containing strictly:

1. **Goal & Scope**: One-sentence objective and the exact list of files allowed to be edited (all other files are off-limits).
2. **Locked Interfaces**: Exact human-authored `struct`/`trait`/signature snippets or `path:line` anchors that must not be altered.
3. **Execution Iron Laws**: 2–3 concrete guardrails (e.g., no unsolicited files, no AI slop/redundant comments, stop if a locked signature blocks work).
4. **Verification**: Exact command(s) that must pass before reporting done (e.g., `cargo test -p mod-quota`).
