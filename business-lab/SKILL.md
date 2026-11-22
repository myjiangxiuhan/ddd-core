---
name: business-lab
description: Help the user investigate and draw one business mainline from a concrete case, using guidance when they need it.
---

# business-lab

This user-invoked skill helps the user describe one case in their own words. It owns the business draft and its explicit mainline confirmation. Business rules, language and design choices belong to the user.

## Start or resume

Read the project working agreement or [the default](references/working-agreement.md), the current conversation and the existing records for this case under `.ddd/business/`. Check the [workflow state](../ddd-core/rules/workflow-state.md) with `workflow_gate.py --state .ddd/workflow-state.json --require business`. Report a missing or contradictory ledger. Use [the interaction rules](../ddd-core/rules/interaction.md) throughout.

Honor pauses the project explicitly chose. In an older copy of the default agreement, `one_micro_question` is a maximum and `write_back_after_cards` is a drafting checkpoint. Story, rules and authority can be accepted together with the mainline. Slice approval remains a separate action in `$ddd-core`.

Start from what the user has just supplied, including an answer, note, diagram or earlier mainline. Quote clear statements directly in the draft. Preserve card IDs and source wording. A normalized interpretation stays `pending` until the user settles it. When one answer supplies the actor, action and outcome, use all three immediately.

## Choose the response

- **Enough to draw.** Show the shortest faithful mainline now, with the source, observable outcome and any material open issue. Use as many business changes as actually occurred. Keep later branches in the notes. A user correction updates the affected part.
- **One gap matters.** In default `adaptive` mode, ask at most one concrete question if its answer changes the current case. Start from the last known event. Use [the question ladder](references/question-ladder.md) for memory cues. When the user says `不知道`, offer a small cue if they want guidance. If the same unknown persists, park it as `pending` and return the draft.
- **User directs the pace.** `引导我` requests one small prompt. `只记录`, `先整理` or `到这里` returns the user's words or draft with zero questions. `自我设计` leaves the drawing to the user. `检查完整性` returns relevant gaps from [the review checklist](references/review-checklist.md). In `coached` mode offer a few memory cues. In `self_authored` mode wait for the user's artifact or explicit request for help.
- **A term is ambiguous.** Consult the glossary or glossary map first. Use the vocabulary layer for `检查术语` or a conflict that changes this case. Any clarification uses this turn's question. Keep other candidates in `term-candidates.md`.

## Record and confirm

Use [the record template](references/mainline-template.md) for story, cards, mainline, branches and evidence. Write the artifacts needed for this case. A Mermaid draft can render the user's own cards. Keep business decisions, recommendations, inferences and unknowns distinct.

Once the user-authored mainline is reviewable, `record-mainline` can record its path in the same turn that shows the draft. The user reviews the mainline as a whole, including material rules and authority. Only explicit acceptance of the version they saw permits `confirm-mainline`. A request to tidy the notes leaves it in draft. If that exact mainline already has confirmation, cite it.

## Stop

Return the changed draft or drawing, any blocking uncertainty and the current stage. Offer the precise next action as a statement when appropriate. After confirmation the next explicit action is `$ddd-core`. Leave technology selection and implementation to their owning workflows.

For a user who wants deeper practice with unknown rules, consult [the learning loop](references/learning-loop.md).
