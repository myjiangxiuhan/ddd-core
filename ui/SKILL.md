---
name: ui
description: Implement View Model-driven UI components without generic CRUD tables or cross-slice edits.
---

# ui: Interface Implementation

## Input
Read ONLY: active slice's `View Model`.
- If the project uses React + Ant Design Pro, ALSO read `references/react-antd-pro.md` and `templates/pages.md` and follow them strictly.

## Iron Laws
- **Anti-Generic-Table**: Never default to a generic CRUD table; interactions must strictly reflect the slice's `View Model`.
- **Single-Stack Lock**: Do not introduce extra UI libraries or hand-roll base primitives already provided by the project stack.
- **Exhaustive States**: Explicitly handle `loading`, `empty`, `error`, and every disabled/hidden state in the `View Model`.
- **Zero Hand-Written API Contracts**: Never invent routes, error codes, or hand-write backend request/response DTO interfaces in frontend code. Import types generated from the backend SSOT (per `docs/skeleton.md`). If the backend DTO or generated types for the active slice do not exist yet, stop and ask before proceeding.

## Output
1. Explain layout and core user flow in **5 lines or fewer**.
2. Output the component code.

Never modify files outside the active slice directory.
