---
rule_version: "3"
id: ddd.grilling
---

# Discovery questions

Use the [interaction rules](interaction.md) inside the active workflow. Keep a decision and its prerequisites together. Reuse an explicit answer from this conversation or a matching confirmed record, including answers volunteered before the question was asked. Resolve observable facts from the repository or source.

1. Identify what the current deliverable actually needs. Set aside future branches and choices already covered. A gap that changes no present decision can stay `pending`.
2. If a draft or result can be produced, return it now. If a choice blocks it, ask the most consequential independent question in plain language. State what would change. Offer concrete options with their trade-offs when helpful.
3. A direct answer settles that choice for the owning skill. Recompute from the answer, including any other issues it resolves. Reopen a settled choice only for a correction, conflicting evidence or changed scope. Return the result as soon as the current task permits.

In `business-lab`, use its adaptive guidance and the user's words. A genuinely blank user can ask for another prompt. If the user explicitly wants a batch in another workflow, include only independent blockers for that same result. Keep proposals labeled `agent_recommendation` and formal confirmations with the owning skill.
