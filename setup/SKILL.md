---
name: setup
description: Explore a repo and bootstrap AI workspace files (lean AGENTS.md, progress.txt, docs/) with a verified baseline check.
---

# setup: AI Workspace Onboarding

## Iron Laws
- **Explore First, Never Guess**: Inspect actual repo files (`Cargo.toml`, `package.json`, `AGENTS.md`, `docs/`, CI configs) before asking anything. Skip questions the repo already answers.
- **Confirm Before Writing**: Never write or overwrite workspace files until the user confirms your proposal.
- **Zero Code Edits**: Never modify business or architecture source code during setup.
- **Lean AGENTS.md**: Project `AGENTS.md` must stay **under 30 lines** (stack, folder conventions, verification commands, `progress.txt` handoff rule).

## Process
1. **Scan Repo**: Report detected stack, existing `docs/`, and build/lint/test commands.
2. **Propose & Stop**: Show the drafted project `AGENTS.md` (<= 30 lines) and detected one-command verification. Wait for explicit user confirmation.
3. **Bootstrap & Verify** (after confirmation):
   - Write/update project `AGENTS.md`, create `progress.txt` (if missing), and ensure `docs/` and `docs/adr/` exist.
   - Run the one-command verification once to confirm baseline status (skip if the repo has no code yet), then stop and report.
