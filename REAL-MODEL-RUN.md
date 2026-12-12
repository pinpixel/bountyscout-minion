# Real model-backed run — local Ollama (12 Dec 2026)

Setup (free, no API key, CPU-only VM, 4 cores / 7.8 GiB RAM):
- Ollama 0.40.22 installed locally; model `qwen2.5:1.5b`
  (Qwen2.5-1.5B-Instruct Q4_K_M GGUF, num_ctx 8192, temperature 0.1,
  standard Qwen2.5 tool-calling chat template).
- `openminion setup --provider ollama --model qwen2.5:1.5b --no-chat`
  (openminion 0.1.26), then `python demo.py --real`.

Verified:
- The real model emits proper structured tool calls through Ollama.
  Direct `/api/chat` test with the `extract_hackathon_facts` tool schema
  returned `tool_calls: [{name: "extract_hackathon_facts",
  arguments: {text: "hello prize $100"}}]` in ~8.4 s.
- The full OpenMinion agent turn runs against the real model
  (llm_calls recorded, real token counts), i.e. provider, session and
  tool wiring are exercised end-to-end with a real LLM, not the stub.

Honest limitation: on this CPU-only VM the 1.5B model generates at
~4.2 tokens/s. A full 3-tool agent turn with the closure judge did not
finish writing brief.md within ~10 minutes (OpenMinion's default
chat_turn_timeout_seconds=90 had to be raised in config first — see
WHAT_WE_LEARNED.md). For a complete real-model demo use Cortensor
Portal (oss-20b) or a GPU host; the deterministic stub transcript
(DEMO-TRANSCRIPT.txt, tool_calls=3, tool_errors=0) remains the
reproducible $0 reference run.
