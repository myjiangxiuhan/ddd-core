---
name: setup
description: Explore a repo and bootstrap static AGENTS.md (iron laws only), progress.txt, and docs/ with a verified baseline check.
---

# setup: AI Workspace Onboarding

## Iron Laws
- **Explore First, Never Guess**: Inspect actual repo files (`Cargo.toml`, `package.json`, `docs/`, CI configs) before asking anything.
- **Confirm Before Writing**: Never write or overwrite workspace files until the user confirms your proposal.
- **Zero Code Edits**: Never modify business or architecture source code during setup.
- **Static AGENTS.md**: Never put volatile facts (stack, commands, folder trees) into `AGENTS.md`; those belong in `docs/skeleton.md`. Write the template below verbatim so `AGENTS.md` stays untouched after onboarding.

## Process
1. **Scan Repo**: Report detected stack, existing `docs/`, and build/lint/test commands.
2. **Propose & Stop**: Show the static `AGENTS.md` template below and detected baseline check command. Wait for explicit user confirmation.
3. **Bootstrap & Verify** (after confirmation):
   - Write project root `AGENTS.md` using the exact template below (skip if already identical).
   - Create `progress.txt` (if missing) with a 3-line header (`Current Slice`, `Completed`, `Next`), and ensure `docs/` and `docs/adr/` exist.
   - Run the detected verification command once to confirm baseline status (skip if the repo has no code yet), then stop and report.

## Static Project `AGENTS.md` Template (Write Verbatim)
```markdown
# AGENTS.md (Static — Do Not Edit During Feature Work)

## Iron Laws
1. **Language**: Converse and write docs in Chinese; keep code and technical terms in English.
2. **Unslop**: Lead with the direct conclusion in plain, concrete language. Ban filler and hedging.
3. **Hard Stop**: Never advance to the next phase or write code early without explicit user confirmation.
4. **Slice Isolation**: During implementation, edit ONLY files inside the active slice directory plus its dedicated thin wiring (adapter/repo impl and entrypoint registration). Never touch shared kernel, global middleware, or other slices.
5. **SSOT Hierarchy**: On conflict, trust **Code/Tests > `docs/domain.md` & `docs/skeleton.md` > `docs/adr/`**. Treat `docs/spec.md` and `docs/slices.md` as point-in-time work orders—never back-sync them.

## Dynamic Project Facts
- Architecture, folder conventions, and one-command verification: see `docs/skeleton.md`
- Current progress and handoff: see `progress.txt`
```
