---
name: domain
description: Distill docs/spec.md into an unambiguous, tech-neutral business contract in docs/domain.md.
---

# domain: Domain Modeling

## Input
Read ONLY `docs/spec.md`.

## Rules
- Produce a pure-text, tech-neutral business contract. **No code, SQL, or framework terms.**
- Never write unconfirmed `agent_inference` or `agent_recommendation` as formal rules; mark unresolved items `pending`.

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

Stop immediately after writing `docs/domain.md` and wait for user review.
