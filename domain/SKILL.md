---
name: domain
description: Distill docs/spec.md into an unambiguous, tech-neutral business contract in docs/domain.md.
---

# domain: Domain Modeling

## Input
Read ONLY `docs/spec.md`.

## Rules
- **Human-Led Discovery (No Auto-Drafting)**: Never generate a full `docs/domain.md` in one shot. Either critique the human's rough draft or calling code (flag missing invariants and boundary leaks), or present 2–3 concrete options with explicit trade-offs for one decision point and let the human choose.
- **Single-Decision Hard Stop**: Advance only one boundary or invariant decision per turn, then stop and wait for explicit confirmation.
- **Pure Text**: Produce a tech-neutral business contract. **No code, SQL, or framework terms.**
- **No Silent Defaults**: Mark unconfirmed inferences/recommendations `pending` with explicit options (A/B). Never promote unanswered or generically-confirmed `pending` items into formal rules.
- **ADR Trigger (Offer Only)**: Only offer to append an entry to `docs/adr.md` when the human finalizes a decision that is non-obvious, hard to reverse, and involves a real trade-off. Keep each entry ≤ 4 lines (Decision + Why/Trade-off). Never write to `docs/adr.md` without explicit human approval.

## Output Template (Write to `docs/domain.md`)

### 1. Ubiquitous Glossary
| Canonical Term | Single Definition | Forbidden Aliases / Confusions |
| :--- | :--- | :--- |

### 2. Bounded Contexts
- List 2–5 independent contexts. For each, state in one sentence what it owns and what it explicitly does NOT own.

### 3. Explicit State Machines
| Entity | Current State | Trigger | Target State | Forbidden Transition Condition |
| :--- | :--- | :--- | :--- | :--- |

### 4. Core Invariants
- List 5–10 unbreakable business rules (e.g., "Quota never goes negative", "Soft delete never frees quota").

### 5. Deferred Capabilities
- List explicitly deferred capabilities (forbidden in current slices). If one constrains the current model, record ONLY the tech-neutral compatibility constraint (e.g., "Reserve a content identity, without choosing storage or cache").

After each single-decision update to `docs/domain.md`, stop and wait for explicit review. Never batch remaining decisions.
