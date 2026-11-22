---
rule_version: "8"
id: ddd.workflow-state
---

# Workflow state ledger

Use `.ddd/workflow-state.json` as the durable coordination record for a project. It records the current slice, decisions, supporting records, and delivery status. It does not replace the user's conversation.

The read-only checker remains available:

```text
python ddd-core/scripts/workflow_gate.py --state .ddd/workflow-state.json --require delivery
```

A user decision transition uses the evidence visible in the current conversation:

```text
python ddd-core/scripts/workflow_gate.py --state .ddd/workflow-state.json --transition confirm-design --evidence "user confirmed the slice design"
```

An application technology decision may record independent components in the same transition:

```text
python ddd-core/scripts/workflow_gate.py --state .ddd/workflow-state.json --transition select-profile --component language:rust:1.95 --component framework:axum:0.8.9 --component runtime:tokio:1.54.1 --component data_access:sqlx:0.9.0 --component migration:sqlx-cli:0.9.0 --evidence "user selected the application components"
```

There is no external approval path. The ledger records the user's evidence and the resulting transition so every collaborator can inspect the same project state.

## Minimum shape

```json
{
  "schema_version": "1",
  "control_mode": "human_led",
  "project": { "goal": "..." },
  "scope": {
    "current_slice_candidate": { "id": "...", "name": "..." },
    "deferred_capabilities": [],
    "out_of_scope": []
  },
  "decisions": [],
  "gates": {
    "phase": "discovery",
    "business_discovery": "not_started",
    "domain_design": "draft",
    "slice_approval": "pending",
    "technology_profile": "pending",
    "delivery": "not_started",
    "review": "not_started"
  },
  "technology_profile": null,
  "active_slice": null,
  "business_artifact": null
}
```

## State meanings

- `business_discovery` records whether the user has supplied a business mainline: `not_started`, `in_progress`, `draft`, or `confirmed`.
- `domain_design` is `draft` or `confirmed`.
- `slice_approval` is `pending` or `approved`; it identifies the current `active_slice`.
- `technology_profile` is `pending` or `selected`; its record names the independently selected application components or an explicit compatibility preset. It does not imply a database server version.
- `database_profile`, `performance_contract`, and `baseline` result are supporting records. UI foundation, practice, and plan files are the source of truth for visual boundaries; older `gates.ui_system`, `gates.ui_practices`, and `gates.ui_design` fields may remain as summaries but are not required when the records are present. Supporting records are validated when a tool uses them; they do not become separate workflow gates.
- `delivery` is `not_started`, `in_progress`, `verified`, or `blocked`.
- `review` is `not_started`, `passed`, or `blocked`.
- If the user corrects a recorded performance contract, `record-performance --performance-record <same-path> --evidence "<correction>"` refreshes its snapshot. Remeasure the corrected contract before claiming verification.
- `history` records the transition, actor, and evidence. A user transition records `actor: user` from the explicit command; it does not claim identity beyond the project history.

## Write rules

The existing `confirm-design` transition binds the named slice design to its reviewed text and answered architecture decisions. Approval must name the same slice as `scope.current_slice_candidate`. Omit a redundant candidate status or keep it consistent with approval. For an older active ledger, add the map and current-rule table to the real design, record any missing structural decision with the user, then use `confirm-design --artifact <path> --evidence "<user words>"` in place. Preserve earlier decisions and history.

Capture the exact Git SHA before testing or reviewing. Keep source, harness, design and configuration in that commit. The ledger, review Markdown, and declared measurement outputs can be written while checking it. A new commit, an uncommitted source change, or a changed recorded baseline requires fresh checks. Finalize evidence-only commits after closing the slice if they would otherwise move the measured HEAD.

```text
python ddd-core/scripts/workflow_gate.py --state .ddd/workflow-state.json --transition verify --commit <tested-sha> --evidence "<acceptance and dependency checks>"
python ddd-core/scripts/workflow_gate.py --state .ddd/workflow-state.json --require complete
```

`--require complete` is read-only and uses the existing closure criteria. It reports outstanding independent review or stale evidence. After a refactor or an older unbound verification, rerun affected checks and any contracted baseline, record `verify` for the tested HEAD, then explicitly invoke `$code-review` for that revision. A failed rerun can record `block`. Review and reset recheck the evidence before writing.

- `$ddd-core` owns scope, decisions, domain design, and the active slice.
- `$business-lab` owns business observations and the user-authored mainline.
- `$adapter-kit` records the selected application components or an explicit compatibility preset. `$performance-loop` records the exact database profile separately.
- `$performance-loop` owns the database profile, performance contract, and baseline records when persistence evidence is needed. `$ui-system`, `$ui-practices`, `$ui-architecture`, and `$template-kit` own their supporting records. A supporting snapshot may be written mechanically after the record is confirmed; none of them silently starts delivery.
- `$delivery-loop` owns one active slice and its verification result.
- `$repair-loop` owns one confirmed failure and its regression evidence.
- `$code-review` is read-only and owns the review result.
- A missing or contradictory ledger blocks the owning skill. Do not create a new gate to hide the contradiction.
