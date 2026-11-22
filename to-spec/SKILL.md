---
name: to-spec
description: Turn confirmed decisions and the current conversation into a reviewable product spec without re-interviewing or implementing it.
---

# to-spec

This is a user-invoked synthesis step. Use it after discovery or wayfinding when the decisions are settled enough to hand to a multi-session build. Do not reopen questions already answered; mark unresolved material as pending instead of inventing it.

## Process

1. Read the workflow ledger, `.ddd/GLOSSARY.md` or `.ddd/GLOSSARY-MAP.md`, ADRs, and the confirmed conversation evidence. Use canonical terms; if a term is ambiguous, stop and use `$domain-modeling` before writing the spec.
2. Link the confirmed slice design when present. Carry its context owners, allowed dependencies and ports through the handoff. Identify the highest public seam for testing. If the seam is disputed, show the alternatives and ask one question.
3. Write one concise spec containing: problem, outcome, user stories, user-owned decisions, domain rules, test decisions, performance constraints and measurement seam when material, non-goals, deferred capabilities, and unresolved questions. Do not include stale file paths or implementation snippets. Keep database-specific SQL and index choices in the later performance adapter record.
4. Return the existing confirmed spec when the decisions, seam and scope still match. For a new or changed spec, show the draft and obtain explicit confirmation of that version.
5. Stop. The next explicit step is `$to-slices` or a bounded `$delivery-loop` when the work is small.

## Hard stops

- Do not interview again for facts already in the conversation.
- Do not publish or implement a spec that still hides a material decision.
- Do not invoke another skill automatically.
