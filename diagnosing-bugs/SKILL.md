---
name: diagnosing-bugs
description: Systematic root-cause bug diagnosis. Reproduces the failure, gathers evidence, and isolates the exact cause before any fix is attempted.
---

# Diagnosing Bugs

Find the verified root cause before changing production code.

## Iron Laws

- **Reproduce First**: Never propose or apply a fix until the bug is reliably reproduced (prefer a minimal failing test or exact repro command).
- **Evidence Over Guessing**: Read the actual error logs, stack traces, and code paths (`path:line`). Form 1–3 explicit hypotheses and eliminate them with evidence.
- **No Shotgun Edits**: Do not blindly tweak production code hoping the error disappears. If temporary instrumentation/logging is needed, remove it before concluding.
- **Confirm Before Fixing**: Present the proven root cause and minimal fix plan first. Only apply the fix after user confirmation (or immediately if the user explicitly asked to diagnose and fix).

## Workflow

1. **Capture Symptom**: Record exact error message, trigger conditions, and expected vs. actual behavior.
2. **Reproduce**: Run or write the smallest repro that fails consistently.
3. **Isolate Root Cause**: Trace the failing path to the exact line/state transition causing the defect.
4. **Report**: Output (a) Repro command/test, (b) Proven root cause with `path:line` citations, and (c) Minimal fix plan.
