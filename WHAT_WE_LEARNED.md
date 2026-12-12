# What We Learned — actionable feedback for OpenMinion / Cortensor

1. **First-run DX:** ship a `openminion init` (or auto-hint on
   ConfigManagerError) that creates a minimal `agents.json` with the
   Ollama/Portal preset, so `Agent().run()` works in <5 minutes.
2. **Document the permission contract up front.** The `min_scope` /
   `idempotent` / `approval_callback` semantics are well-designed but
   discoverable only by reading `tools/decorator.py`. One docs page with
   the READ_ONLY example would save every hackathon builder an hour.
3. **Make approval resumable from the SDK.** Either honour the
   "reply allow_once" flow in embedded `Agent.run()` sessions or remove
   that instruction from the policy prompt when no chat channel exists.
4. **Name tool results.** Include `name`/`tool_call_id` in the wrapped
   tool-result message; small/local models (Portal oss-20b, Ollama)
   struggle to attribute anonymous results in multi-tool loops.
5. **Publish the closure-judge schema** (or a `--no-closure-judge` dev
   flag) so offline/stub testing can reach a verified-complete turn.
6. **Error surfacing:** ProviderError should chain the underlying
   transport error (e.g. httpx InvalidURL from NO_PROXY) instead of
   "failed before it could return a decision".
7. **What we liked:** provider presets incl. first-class
   `cortensor-portal`; deterministic tool grounding pattern works well;
   run stats/metadata are rich enough for real diagnostics.
