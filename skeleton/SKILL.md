---
name: skeleton
description: Design and verify a Walking Skeleton (reuse mature starter or build greenfield boundaries) before slicing.
---

# skeleton: Walking Skeleton

## Input
Read ONLY `docs/domain.md` + user's project type and tech stack.

## Iron Laws
- **Zero Business Logic**: Output ONLY a minimal shell that compiles, boots, and passes 1 empty test.
- **Blueprint First**: Never create folders, pull templates, or write configs until the user approves `docs/skeleton.md`.
- **Domain-First Derivation**: Define or confirm pure domain models and port traits first. Derive SQL migrations and `infra-*` implementations from the domain; never let SQL schema design dictate domain boundaries.
- **No Bulk Scaffolding**: Never auto-generate full multi-crate implementations in one turn. Confirm the minimal workspace layout first, then create only the approved baseline files.

## Step 0: Startup Check
- **Optional Playbook Discovery**: Before drafting `docs/skeleton.md` or initial `docs/adr/`, check for `.md` playbooks in this skill's bundled `references/playbooks/` directory and the project workspace's `playbooks/` directory (if any). If found, list them and ask the user whether to mount one as default stack preferences (or skip). If selected, read the chosen playbook and apply its conventions to `docs/skeleton.md` and initial `docs/adr/` (allowing project-specific overrides). If none exist, skip silently.

## Step 1: Track Selection (Pick One with User)
- **Path A — Reuse Mature Starter** (Admin / Back-office / Standard Web):
  - Adopt a proven starter (e.g., Vben Admin, AntD Pro, or team starter). **Never reinvent the wheel.**
  - Focus on subtraction & wiring: strip demos, lock folder conventions, wire layout/routing/auth/error/HTTP wrappers.
- **Path B — Greenfield Skeleton** (Custom Product / CLI / Desktop / Core Backend / Tooling):
  - **Core vs. Adapters**: Pure business logic must not depend on DB, network, or UI frameworks.
  - **Compiler-Enforced Boundaries**: Map bounded contexts from `docs/domain.md` to physical modules/packages/crates with strict dependency direction.
  - **Minimal Foundation**: Unified error type, config/logging entry, and (if UI exists) global layout shell only.
- **Path C — Skeleton Evolution** (Upgrading an Existing Architecture):
  - Split new modules/crates, tighten dependency boundaries, or upgrade shared foundation (errors/auth/layout) while keeping existing business behavior intact and all tests green.

## Step 2: Blueprint (Write `docs/skeleton.md` and Stop)
Must include:
1. **Selected Path** (Starter choice & strip list, or Greenfield architecture).
2. **Physical Directory Tree & Dependency Direction** (who may import whom, and what is forbidden).
3. **One-Command Verification** (build + lint + test command).
- **Interface Contract & Type Sync (If Applicable)**: Only when the project has a client-server or cross-process API boundary, ask the user to lock down the wire format (e.g., REST/GraphQL/gRPC, envelope style, error convention) and type-sync mechanism (e.g., `ts-rs`, `openapi-typescript`, Protobuf) in `docs/skeleton.md`. Skip for non-API projects (CLI, libraries, standalone apps).
- **Concurrency & Data Boundaries (If Applicable)**: Only when the project involves persistent storage or concurrent writes to shared state, ask the user to lock down in `docs/skeleton.md` or initial `docs/adr/`: (1) global lock ordering across shared resources, (2) transaction/critical-section boundaries (e.g., no external I/O inside locks), and (3) cross-module data access rules (e.g., referential integrity and cross-boundary query policy). Skip for stateless, single-threaded, or pure client/CLI tools.

Stop and wait for user approval.

## Step 3: Build & Verify (After Approval)
1. Build/strip the skeleton according to docs/skeleton.md (do NOT edit static AGENTS.md).
2. Add and pass 1 empty smoke test; ensure the full verification command is green.
3. Stop and hand off to `slices` (the first completed slice becomes the project's canonical reference sample).
4. Record any major architectural trade-off or Path C evolution in `docs/adr/YYYYMMDD-<topic>.md` (<= 15 lines: Context, Decision, Consequences; append-only, never edit past ADRs).
