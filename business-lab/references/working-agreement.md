---
rule_version: "2"
id: business-lab.working-agreement
---

# Human-led working agreement

Use these defaults when the project has no chosen cadence. Save the user's preferences in `.ddd/working-agreement.md` when they change them.

```yaml
control_mode: human_led
decision_owner: user
diagram_author: user
interaction_mode: adaptive
ai_question_policy: one_micro_question
ai_suggestion_policy: options_when_blank
blank_protocol: concrete_case_then_options
review_policy: checklist_only
question_budget_per_turn: 1
agent_permissions:
  - quote_user_language
  - organize_observations
  - ask_frontier_questions
  - detect_contradictions
  - render_user_words_as_draft
agent_forbidden:
  - choose_business_terms
  - invent_actors_or_rules
  - choose_boundaries
  - choose_material_code_structure
  - choose_aggregates
  - choose_technology
  - write_implementation
required_confirmations:
  - mainline
```

Modes:

- `adaptive`: default. The agent drafts from what the user supplied. It asks one memory prompt when a gap blocks the case or the user wants guidance.
- `self_authored`: the user writes or draws first; the agent records and runs the checklist only after the user asks for review.
- `coached`: the user requests a prompt. Start with one concrete memory cue. Offer a few possible reminders, including `不知道/其他`, when that helps the user recall the case.

`question_budget_per_turn: 1` is a ceiling. A complete answer or a request for notes can use zero questions. In an older agreement, `write_back_after_cards` is a drafting checkpoint. The user can review story, rules and authority together with the mainline unless they explicitly requested separate pauses. Slice approval belongs to `$ddd-core`. `options_when_blank` makes options a recovery aid, not a recommendation. The user can switch to `只记录`, `检查完整性`, `引导我`, or `自我设计` at any time. `human_led` is the default when this file or the ledger does not specify a different mode.
