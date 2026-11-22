---
rule_version: "7"
id: ddd.interaction
---

# Interaction and ownership

User-invoked skills own their workflow. Model-invoked methods return evidence or a proposed question to that owner. The owning skill speaks once for the whole turn.

## Before asking

Use the user's current words, prior answers for this case, confirmed records and repository facts. A direct choice answers the decision it names. A lockfile establishes an installed version. A recommendation stays `agent_recommendation` until the user adopts it. When new evidence conflicts with a prior decision, show exactly what changed.

Produce whatever the evidence already supports in the current invocation. Put unknowns that can wait in the draft as `pending`. If no user decision blocks the current result, return it with zero questions. If a material choice blocks it, ask the smallest question whose answer changes that result. Normally ask at most one, even when vocabulary and design methods both see gaps. Batch independent blocking decisions when the user asks to settle them together. Required approvals stay separate.

A request such as “先整理”, “只记录”, or “到这里” ends the interview for this turn. Return the supported draft and any consequential unknown. A requested coaching turn can still offer one concrete prompt. On “继续”, resume the existing work at its recorded stage. Silence, uncertainty and a request for a draft never supply approval.

## Core pauses

| Current state | Explicit user action | Result |
| --- | --- | --- |
| Business mainline shown as a draft | Confirm that mainline | `business_discovery: confirmed` |
| Current slice design shown, including its structure | Confirm that design | `domain_design: confirmed` |
| Confirmed design | Separately approve one named slice | `slice_approval: approved` and set `active_slice` |
| Approved slice | Select the application components in `$adapter-kit` | `technology_profile: selected` |
| Selected profile | Invoke `$delivery-loop` | Implement the active slice |
| Confirmed delivery failure | Invoke `$repair-loop` | Reproduce and repair one failure |
| Verified delivery | Invoke `$code-review` | Independently review the verified commit |

Record the user's explicit evidence for the particular transition. A correction changes the draft. Confirm the corrected version when the user explicitly accepts it. Internal draft writes, start markers and evidence snapshots can occur in the owning invocation.

Supporting UI, template, database and performance records carry their own scope, status and user evidence. Reuse a confirmed record where its scope, version and material choices still match. A change to those choices goes back to its owner. A slice-specific approval applies to that slice alone.

## Stop

Report the exact blocker if a required ledger or record is missing, malformed or contradictory. End with the result or the precise next explicit action. Another user-invoked skill starts only when the user invokes it. Keep decisions in the project and use its normal Git history.
