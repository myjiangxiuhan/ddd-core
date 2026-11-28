---
name: retro
description: Post-mortem for AI mistakes or drift; prioritize automated backpressure before distilling a single No-op-tested rule.
---

# retro: Drift Post-Mortem

## Trigger
Run whenever AI breaks existing behavior, makes a wrong edit, or drifts from business intent.

## Process
1. **Root Cause**: State in 2 sentences what broke and why AI made the mistake (missing type, missing test, or missing rule).
2. **Backpressure First**: Check if a **unit test, type constraint, or lint rule** can permanently block this mistake. Never use prose for what a machine can enforce.
3. **No-op Rule**: Only if machines cannot catch it, distill **1 hard rule (<= 20 words)** for the project's `AGENTS.md`.
   - **No-op Test**: If deleting the sentence wouldn't change future behavior, do not write it.

## Output & Confirmation
Present the proposed test/lint or 1-sentence rule. Write to the project's test suite or `AGENTS.md` ONLY after user confirmation.
