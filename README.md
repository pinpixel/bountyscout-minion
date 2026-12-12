# BountyScout Minion — hackathon triage agent on OpenMinion 0.1

Built for **Cortensor Hackathon #5** (OpenMinion Builder Challenge).
BountyScout reads hackathon/bounty page text and produces a grounded
**BUILD / BUILD SMALL / SKIP** brief: prizes, dates, entry-fee/hardware/
video/wallet signals, and a 0–100 feasibility score with reasons.
The model orchestrates; **numbers always come from deterministic tools**,
never from model memory — the agent cannot invent a prize or a deadline.

## OpenMinion building blocks used
- **Agent + Python SDK** (`from openminion import Agent, tool`, openminion 0.1.26)
- **Tools with permission scopes**: read-only tools declared
  `@tool(min_scope="READ_ONLY", idempotent=True)` run without confirmation;
  the one write tool (`write_brief`) goes through the **approval gate**
  (`approval_callback` in the demo = the human operator).
- **Sessions/memory**: runtime persists session + memory state under
  `.openminion/`; the demo reuses a named session.
- **Providers**: Cortensor Portal preset (`cortensor-portal`,
  `CORTENSOR_API_KEY`), Ollama (no credential), or any OpenAI-compatible
  endpoint. Portal is optional for qualification and not required here.
- **Diagnostics**: run stats (llm_calls, tool_calls, tokens, duration)
  printed from `AgentRunResult.stats`.

See `BUILDING_BLOCKS.md` and `WHAT_WE_LEARNED.md` for what worked, what
broke, and reproducible rough edges.

## Quick start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt        # openminion>=0.1.26,<0.2
python demo.py --offline               # deterministic pipeline, no model
python demo.py                         # real OpenMinion runtime + local stub model ($0)
python -m pytest tests -q              # 3 tests
```

### Real model-backed run (Portal / Ollama / OpenAI-compatible)
```bash
# Cortensor Portal (if you have access):
export CORTENSOR_API_KEY=...           # never commit this
openminion setup --provider cortensor-portal --model oss-20b --no-chat
python demo.py --real
# or local Ollama (free, no key):  openminion setup --provider ollama --no-chat
```

## Honest limitations
- `demo.py` (default) uses a **deterministic local stub** speaking the
  OpenAI chat-completions tool protocol so the unmodified OpenMinion
  runtime, tool loop, permission gate and session handling run end-to-end
  for $0. It is **not** a real LLM and is labelled as such everywhere.
  The closure-judge phase cannot be satisfied by the stub, so the turn ends
  "marked unverified" after all 3 tools executed successfully
  (see `DEMO-TRANSCRIPT.txt`: tool_calls=3, tool_errors=0, brief written).
  Use `--real` with Portal/Ollama for a fully model-backed run.
- A real model-backed run was done locally with Ollama +
  Qwen2.5-1.5B-Instruct (CPU-only): structured tool calls verified,
  full agent turn exercised; at ~4.2 tok/s the 3-tool turn did not
  finish within ~10 min on this VM. Details: REAL-MODEL-RUN.md.
- Fact extraction is regex-based (USD prizes, English dates, keyword
  signals); always verify on the official page before submitting.

MIT licensed. PIN MEDIA. No reward is guaranteed by using this tool.
