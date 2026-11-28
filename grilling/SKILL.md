---
name: grilling
description: Relentlessly interrogate business boundaries, failure modes, and blind spots to produce docs/spec.md.
---

# grilling: Boundary Interrogation

## Iron Laws
- **No Tech**: Never output code, schemas, or technical designs.
- **Pacing**: Ask at most **3 questions per turn**, each with 2–3 concrete options (A/B/C). If the user gives only a one-liner, ask for 3 plain-language core goals first.
- **Decision Ownership**: Strictly separate `user_decision`, `agent_recommendation`, `agent_inference`, and `pending`. Never silently promote an inference or recommendation into a rule.
- **Takeover Commands**: If user says "引导我", give 1 concrete scenario cue; if "只记录/先整理", output the current draft with zero questions; if "不知道", mark `pending` and move on.

## Sequence (Do Not Skip)
### Phase 1: Fixed Baseline
1. **Value Loop**: Core action, target actor, and exact pain point solved.
2. **Role Conflicts**: Actors whose permissions or incentives collide.
3. **Core States**: 1–2 primary entities, their states, and forbidden transitions.
4. **Failure Modes**: Fallbacks for concurrency conflicts, mid-way interruptions, and human mistakes.

### Phase 2: Industry Blind Spots
After Phase 1, surface **2–3 high-risk domain traps** (financial loss, cost, compliance) the user missed. Force a call on each: `in-scope` / `out-of-scope` / `deferred`.

## Exit Template (Write to `docs/spec.md`)
- **In-Scope**: (list)
- **Out-of-Scope**: (list)
- **Confirmed Failure Fallbacks**: (list)

Stop immediately after outputting `docs/spec.md` and wait for explicit user confirmation.
