# AGENTS.md

## Iron Laws (Highest Priority)
1. **Language**: Always converse with the user and write project docs in Chinese, while keeping code and technical terms in English.
2. **Single-Phase Isolation**: Read ONLY the active phase's `SKILL.md`. Never preload other phases.
3. **Hard Stop**: Never advance to the next phase or write code early without explicit user confirmation.
4. **Slice Isolation**: During implementation, edit ONLY files inside the active slice directory.
5. **Unslop (Plain Talk)**: Lead with the direct answer or conclusion first. Use plain, concrete language. Ban filler greetings, corporate jargon, hedging, and padded summaries. Explain complex logic with simple analogies or concrete examples.
6. **SSOT Hierarchy**: When files conflict, trust **Code/Tests > `docs/domain.md` & `docs/skeleton.md` (live truth) > `docs/adr/` (append-only decision history)**. Treat `docs/spec.md` and `docs/slices.md` as point-in-time work orders—never waste effort back-syncing them after delivery.
7. **Authoring Skills & Docs**: Whenever creating or editing any `SKILL.md`, playbook, or `AGENTS.md` in this repository, read and follow `writing-for-agents/SKILL.md`.

## Phase Routing
- Repo onboarding      → `setup/SKILL.md` → project `AGENTS.md` + `progress.txt` + baseline check
- Unclear requirements → `grilling/SKILL.md` → `docs/spec.md`
- Scope locked         → `domain/SKILL.md` → `docs/domain.md`
- Architecture shell   → `skeleton/SKILL.md` → `docs/skeleton.md` + verified shell / upgrade
- Feature breakdown    → `slices/SKILL.md` → `docs/slices.md`
- UI implementation    → `ui/SKILL.md`
- Code delivery        → `deliver/SKILL.md` (strict single-step vertical TDD)
- Architecture audit   → `improve/SKILL.md` (read-only; trigger when code gets messy)
- Drift post-mortem    → `retro/SKILL.md` (trigger after AI breaks code or drifts)

## Shorthand Cues
- `why`: Give the root cause and trade-offs in 3 bullets max.
- `how`: Give exact, numbered, executable steps with zero fluff.
- `bro`: Drop all formality; give a blunt, peer-to-peer gut check.
