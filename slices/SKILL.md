---
name: slices
description: Decompose docs/domain.md and docs/skeleton.md into vertical slices with HITL/AFK tags and View Models.
---

# slices: Vertical Slice Decomposition

## Input
Read ONLY `docs/domain.md` and `docs/skeleton.md`.

## Rules
- Split by **independent business use case** (Vertical Slices). **Never split by horizontal layers** (Controller/Service/DAO).

## Output Template (Write to `docs/slices.md`)
Every slice must include these 5 items:
1. **Slice Name & Path**: Follow the path convention in `docs/skeleton.md` (e.g., `features/<name>/`).
2. **Oversight Tag**:
   - `[HITL]` (core business trade-offs or complex UX; requires human step-by-step review)
   - `[AFK]` (rules fully locked; safe for autonomous TDD execution)
3. **Input & Output**: One sentence stating inputs and observable outcome.
4. **Linked Invariants**: Which invariants from `docs/domain.md` this slice must enforce.
5. **View Model** (if UI applies):
   | Business State | UI Representation | Disabled / Hidden Actions |
   | :--- | :--- | :--- |

Stop immediately after writing `docs/slices.md` and wait for the user to pick the first slice.
