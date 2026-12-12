# Building Blocks Tested (openminion 0.1.26, Python 3.12)

| Block | Used | Result |
|---|---|---|
| Agent execution | `Agent(instructions, tools, session_id).run(prompt, approval_callback=...)` | ✅ 3/3 tools executed, brief written |
| Tools | `@tool` x3 (extract / score / write) | ✅ |
| Permissions | `min_scope="READ_ONLY"` vs write tool + `approval_callback` | ✅ read tools auto-run; write tool gated, approved by operator callback |
| Sessions | named `session_id`, state under `.openminion/` | ✅ persisted |
| Memory | runtime memory capture in run metadata | ⚠️ observed in metadata, not directly exercised |
| Models/providers | `openminion setup --list-providers` (incl. `cortensor-portal`, `ollama`), custom `--base-url` | ✅ config written; Portal itself not tested (no access) |
| Diagnostics | `AgentRunResult.stats` | ✅ llm_calls/tool_calls/tokens/duration |
| Delegation/subagent, skills, tasks, scheduling | — | not used (kept scope small) |

## What worked
- `pip install openminion` (0.1.26) and the documented `Agent`/`tool` facade.
- Provider presets are discoverable offline: `setup --list-providers --json`
  lists `cortensor-portal` (https://api.cortensor.app/v1, model `oss-20b`)
  and credential-free `ollama`.
- Permission model is real: an undeclared custom tool is classified
  WRITE_SAFE/unknown-reversibility and the policy asks for confirmation;
  declaring `min_scope="READ_ONLY", idempotent=True` fixes read tools, and
  `approval_callback(tool_name, args, approval_id) -> bool` resolves writes.

## What broke / rough edges (reproducible)
1. **No config = hard error, weak guidance.** `Agent(...).run()` without
   `~/.openminion/agents.json` raises `ConfigManagerError: config file not
   found`. A hint pointing at `openminion setup` would help first-time builders.
2. **Approval by chat reply did not resume an embedded run.** The policy
   prompt says "Reply exactly yes or allow_once…", but calling
   `agent.run("allow_session")` afterwards re-asked instead of resuming
   (even with a fixed `session_id`). The working path is
   `approval_callback`, which the prompt never mentions.
3. **Duplicate tool-call IDs → state machine error.** A model endpoint that
   returns the same tool-call `id` twice triggers
   `RUNTIME_ERROR: session event idempotency conflict`. Unique IDs fix it;
   a clearer error naming the duplicated ID would speed debugging.
4. **Tool results lose the tool name.** Results arrive wrapped as
   `{"status":"success","outputs":{"data":"<json string>"}}` with no
   `name` field, so a model must classify results by content. Including
   the tool name would make multi-tool loops more robust for small models.
5. **Closure judge is opaque with non-OpenAI endpoints.** With a local
   OpenAI-compatible stub, all tools succeeded yet the turn ended
   "[act] closure judgment unavailable; turn marked unverified".
   Documenting the judge's expected output schema would let builders
   test fully offline.
6. **Environment gotcha (not an SDK bug):** bracketed IPv6 entries in
   `NO_PROXY` make httpx raise `InvalidURL: Invalid port: ':1]'`, surfaced
   only as a generic ProviderError. Normalising `NO_PROXY` in `demo.py`
   works around it; surfacing the root cause in ProviderError would help.
