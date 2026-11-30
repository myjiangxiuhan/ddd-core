---
name: deliver
description: Deliver the active slice via strict single-step vertical TDD and pass all project verification commands.
---

# deliver: Single-Step Vertical TDD

## Input
Read ONLY: active slice definition + linked invariants from `docs/domain.md`.
- If the project uses Rust, ALSO read `references/rust.md` and follow it strictly.

## Iron Laws
- **Locked Signatures**: Never silently alter human-authored domain structs, error enums, or port trait signatures. If a signature blocks implementation, stop and propose the change first.
- **Small Batches & Plan First**: Before editing production code, state target files and minimal change plan in ≤ 5 bullets; wait for approval. Keep each edit focused on the current micro-step.
- **Slice Isolation**: Edit ONLY files inside the active slice directory, plus its dedicated thin wiring (e.g., slice-specific repo/adapter implementation, DTO/route/entrypoint registration). Never modify shared kernel, global middleware, or other slices.
- **Multi-Resource Lock Order & Data Boundaries**: Whenever a slice locks or mutates 2+ shared resources in one transaction/critical section, or reads data across module boundaries, verify compliance with `docs/skeleton.md` and `docs/adr/` before coding. If a new resource combination lacks a defined global lock order, HARD STOP, confirm with the user, and record it in `docs/adr/` before proceeding.

## Iron Law: Strict Single-Step Vertical TDD
**Never write all tests up front. Never implement the whole slice in one shot.**

Loop these 3 steps, testing **1 rule at a time** (prioritize invariants and failure modes):
1. **Red**: Write **1** minimal failing unit test; run and confirm it fails.
2. **Green**: Write the **minimal** code to make that 1 test pass; run and confirm it passes.
3. **Next**: Repeat until all happy paths and failure modes of the active slice are covered.

## Deslop Pass (Before Exit)
Inspect `git diff` and strip AI-generated slop without changing behavior:
- Remove redundant comments that merely restate the code.
- Remove defensive checks or `try/catch` on trusted internal paths.
- Flatten deep nesting with early returns and remove type-bypass hacks (e.g., `any`).

## Exit Condition
Run all verification commands defined in docs/skeleton.md (or the repo's standard build/lint/test commands if no docs/skeleton.md exists). Once green, report results and stop. Never refactor or edit other slices.

## Mode: Parallel Wave Dispatch (Opt-In, Multi-Crate Tasks Only)

Use ONLY when a task spans ≥ 2 independent modules/crates AND all shared `struct`/`trait` signatures are already locked by the human. For small slices, stay single-threaded.

1. **Scout First**: Run a read-only `research` (Scout mode) brief once and share it with all subagents to avoid redundant codebase scanning.
2. **Plan & Hard Stop**: Output a Wave plan (max 3 concurrent subagents per wave) with strictly disjoint file ownership (orchestrator edits shared files like root `Cargo.toml` beforehand). **STOP and wait for explicit human approval before spawning subagents.**
3. **Orchestrator-Only + Isolated Worktrees**: Create one integration branch. The main agent orchestrates only (writes no business code) and spawns each subagent in an isolated `git worktree` with a self-contained `handoff` micro-ticket (goal, allowed files, locked signatures, test command).
4. **Fail Fast & Single-Pass Review**: If any subagent hits a locked-signature mismatch or repeated test failure, halt that track and escalate to the human—never alter locked signatures. After merging all waves into the integration branch and passing full tests, run `code-review` once (max 1 fix round), then stop for human review.
