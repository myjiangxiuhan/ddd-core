---
name: research
description: Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user wants a topic researched, docs or API facts gathered, or reading legwork delegated to a background agent.
---

Spin up a background agent with a fresh context window to do the research so you keep working while it reads (if background sub-agents are unavailable, run in the current session).

Its job:
1. **Pin local context first**: Check local lockfiles/manifests (`Cargo.lock`, `package.json`, `*.csproj`) if the question involves a project dependency so you research the exact version in use.
2. **Primary sources only**: Investigate against official docs, source code, specs, or first-party APIs—not secondary write-ups. Follow every claim back to the source that owns it. Mark anything unconfirmable as `Unverified`.
3. **Write one Markdown file**: Capture the findings in a single Markdown file, citing each claim's source (`path:line` or `URL + version`). Do not modify any source code or config files.
4. **Save by convention**: Save where the repo already keeps research notes; if none exists, default to `docs/research/<topic>.md` and report the exact path.
