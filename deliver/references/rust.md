# Rust Engineering Iron Laws

1. **Parse, Don't Validate**: Never pass raw primitives (`String`, `i64`) across core logic. Encode business rules and states in NewTypes or Enums; validate at construction (`new` / `TryFrom`).
2. **Anti-Spaghetti Limits**: Max **60 lines** per function, max **3 levels** of nesting. Extract semantic helpers or push logic down into domain modules.
3. **Explicit Errors**: Use `thiserror` error enums in domain/lib layers and propagate via `?`. Never use `unwrap()` or `expect()` in core paths.
4. **Thin Entrypoints (if Web / DB)**: Handlers do only 3 things: extract input → call 1 use-case function → return response. No SQL or business branching in handlers; auth/logging go in middleware; pass transactions explicitly.
5. **Backpressure**: Every edit must pass `cargo clippy -- -D warnings && cargo test`.
