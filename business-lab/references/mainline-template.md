---
rule_version: "2"
id: business-lab.mainline
---

# Business mainline practice

Start with the user's words. Reuse the recorded `business_artifact` for this case. The default mainline is `.ddd/business/mainline.md`. Alongside it, use `story.md` for source quotes, `cards.yaml` for stable card IDs, `mainline.mmd` for a requested drawing, `questions.md` for open issues and `term-candidates.md` for unresolved words. Create each supporting file when the case has content for it.

## Story

- Scenario:
- Person telling the story:
- Trigger in their words:
- Promise in their words:
- Concrete example:
- Evidence source:

## Open questions

Keep only unresolved points relevant to this case, with the words or evidence needed to settle them. Use the [question ladder](question-ladder.md) when the user wants guidance.

## Mainline sentences

Write one sentence per observed business change. Short cases can end after one or two changes.

`[actor] [does something]`, causing `[observable change]`.

Mark unknowns as `[question: ...]`; do not smooth them over.

## Card table

| id | kind | wording from user | owner/authority | evidence | status |
| --- | --- | --- | --- | --- | --- |
| C1 |  |  |  |  |  |

Kinds are `trigger`, `command`, `business_event`, `policy`, `actor`, `read`, and `question`.

## Branches

| branch | starts after | user-named rule | outcome | status |
| --- | --- | --- | --- | --- |
|  |  |  |  |  |

## Boundary candidates

Record only a business difference the user can point to:

| candidate | vocabulary difference | authority difference | consistency/promise difference | status |
| --- | --- | --- | --- | --- |
|  |  |  |  | pending |

`status: confirmed` means the user confirmed the observation. It does not mean a bounded context or aggregate has been approved.
