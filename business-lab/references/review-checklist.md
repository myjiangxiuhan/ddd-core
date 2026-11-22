---
rule_version: "2"
id: business-lab.review-checklist
---

# Business artifact review checklist

This checklist finds missing evidence and contradictions. It cannot prove that a business model is complete. The agent reviews the user's artifact; it does not fill missing cells with plausible rules.

## Coverage dimensions

| id | dimension | inspect |
| --- | --- | --- |
| R1 | scenario | one concrete case, scope, and evidence source |
| R2 | trigger | the real event that starts the case |
| R3 | promise | observable completion and who confirms it |
| R4 | actors | initiator, executor, beneficiary, authority, and affected business object |
| R5 | mainline | the necessary business changes in the order the user described |
| R6 | vocabulary | canonical terms, aliases, overloaded words, and context |
| R7 | state/event | conditions versus changes that already happened |
| R8 | rules | permissions, invariants, decisions, and timing constraints |
| R9 | branches | refusal, expiry, duplicate, cancellation, retry, compensation, and human judgement |
| R10 | lifecycle | create, change, archive/delete, restore, ownership, visibility, and retention |
| R11 | evidence | the person, record, observation, or user decision supporting each material claim |

## Review output

Inspect the applicable dimensions against the supplied case. Show the material gaps or contradictions first. Use the full table when the user asks for a detailed review.

| id | observed user evidence | status | missing or conflicting evidence | one question only if requested |
| --- | --- | --- | --- | --- |
| R1 |  | pending |  |  |

Preserve the user’s wording and card IDs. Mark an unsupported detail `pending` and a dimension outside this case `not_applicable`. A request for a completeness check ends with the findings. Ask about one blocker only when the user requests guidance.

## Completeness boundary

Use `record-mainline` for a reviewable draft. Resolve contradictions affecting this case before asking for `confirm-mainline`. Keep later work outside the current promise. Explicit user acceptance of the displayed mainline owns the handoff.
