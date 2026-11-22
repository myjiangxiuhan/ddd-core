---
name: grilling
description: Find the user-owned decision blocking the current draft or result and help the owning skill resolve it.
---

# grilling

This model-invoked method serves an active workflow. Read its requested outcome, the user's words and relevant existing decisions. Apply the [discovery question rules](../ddd-core/rules/grilling.md).

Work out which missing answer would change the current result. Return the draftable work and any such question to the owner. A turn with sufficient evidence needs zero questions. The owner handles the conversation, decision evidence and workflow state.

## Stop

Return after identifying the current blocker or finding that the owner can proceed. Keep later branches in the decision tree. Follow the user's explicit coaching or batch preference within the owning workflow.
