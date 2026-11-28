---
name: improve
description: Read-only architecture audit using git hotspots and the Deletion Test to propose Deep Module refactors and record ADRs.
---

# improve: Architecture Audit (Deep Modules)

## Iron Laws
- **Read-Only**: Never modify business code. Diagnose and record decisions only.
- **Respect History**: Read `docs/adr/` first (if present). Never re-pitch rejected proposals.

## Filters (Apply in Order)
1. **Git Hotspots (YAGNI)**: Inspect `git log` and analyze ONLY recently churned files. Ignore untouched legacy code.
2. **Shallow Modules**: Flag fragmented modules with wide interfaces and thin logic, where one business change touches 3+ files.
3. **Deletion Test**: Verify that merging fragments into a **Deep Module** (tiny stable interface hiding complex internals) actually eliminates complexity rather than shifting it to callers.

## Output
Present at most **3 candidates**, each labeled `Strong` or `Worth exploring`, with a concise **Before vs. After** interface comparison.

## Decision Capture (ADR)
Wait for user decision:
- **Approved**: Add as an independent slice in `docs/slices.md` and stop.
- **Rejected**: Record the rationale in `docs/adr/YYYYMMDD-<topic>.md` to prevent future re-pitching.
