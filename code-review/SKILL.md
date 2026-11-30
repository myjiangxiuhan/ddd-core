---
name: code-review
description: Independent, read-only code review focused on domain boundaries, locked human signatures, correctness/concurrency risks, and AI slop.
---

# Code Review

Inspect changes with fresh eyes and report concrete defects before anything is merged or accepted.

## Iron Laws

- **Read-Only**: Never edit source files, tests, or configs during review. Report findings and wait for human direction.
- **Evidence Only**: Cite exact `path:line` and the concrete failure mode or violated rule. Skip subjective style preferences.
- **No Invented Nits**: If the diff is clean and safe, say so directly.

## Review Checklist

1. **Domain & Scope Boundaries**: Check that human-authored domain aggregates, invariants, and port traits were not silently altered; flag cross-module leaks, out-of-scope edits, or `infra-*` details creeping into domain logic.
2. **Correctness & Concurrency**: Check transaction boundaries (no external/file I/O inside DB transactions), lock ordering, error handling (no unguarded `.unwrap()` or swallowed errors), and boundary/concurrency edge cases.
3. **Tests & Contracts**: Verify tests prove real behavior and invariants rather than mirroring mocks; check API/DTO/type contract alignment.
4. **Cut AI Slop**: Flag redundant comments explaining obvious code, dead code, speculative abstractions, or unnecessary defensive branches.

## Output Format

1. **Findings** grouped by severity (`Blocker` / `Warning` / `Slop`), each with `path:line`, concrete risk, and minimal fix direction.
2. **Verdict**: `Approve`, `Request Changes`, or `Needs Human Decision` (list exact questions if a design trade-off needs human call).
