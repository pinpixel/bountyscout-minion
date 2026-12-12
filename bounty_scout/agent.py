"""OpenMinion agent wiring: Agent + @tool + sessions/memory via runtime config.

Model path (in priority order):
 1. Cortensor Portal  (provider preset `cortensor-portal`, CORTENSOR_API_KEY)
 2. Any OpenAI-compatible endpoint configured via `openminion setup`
 3. Local Ollama       (provider preset `ollama`, no credential)
 4. Deterministic stub server in this repo (demo only, clearly labelled)
The deterministic tools are identical in every path.
"""
import json, pathlib
from .tools_core import extract_facts, score_feasibility, make_brief

def build_agent(config_path=None, name="bounty-scout"):
    from openminion import Agent, tool  # imported lazily: core tools work without SDK

    @tool(min_scope="READ_ONLY", idempotent=True)
    def extract_hackathon_facts(text: str) -> str:
        """Extract prizes, dates and requirement signals from hackathon page text. Returns JSON."""
        return json.dumps(extract_facts(text))

    @tool(min_scope="READ_ONLY", idempotent=True)
    def score_hackathon(facts_json: str, days_available: float) -> str:
        """Score feasibility 0-100 from extracted facts JSON and days left. Returns JSON."""
        return json.dumps(score_feasibility(json.loads(facts_json), days_available))

    @tool(idempotent=True)  # local write: policy asks, demo approves allow_session
    def write_brief(name: str, facts_json: str, scoring_json: str, out_path: str) -> str:
        """Write a Markdown bounty brief to out_path and return the brief text."""
        brief = make_brief(name, json.loads(facts_json), json.loads(scoring_json))
        pathlib.Path(out_path).write_text(brief)
        return brief

    return Agent(
        name=name, config_path=config_path, session_id="bounty-scout-demo",
        instructions=(
            "You are BountyScout, a hackathon triage agent. For any hackathon text: "
            "1) call extract_hackathon_facts, 2) call score_hackathon with the days left, "
            "3) call write_brief. Never invent prizes or dates: only use tool outputs. "
            "End with the verdict and the top three reasons."),
        tools=[extract_hackathon_facts, score_hackathon, write_brief])

def run_offline(name, text, days_available, out_path):
    """Same workflow without a model (fallback / CI). Honestly labelled."""
    facts=extract_facts(text); scoring=score_feasibility(facts, days_available)
    brief=make_brief(name, facts, scoring)
    pathlib.Path(out_path).write_text(brief)
    return {"mode":"offline-deterministic","facts":facts,"scoring":scoring,"brief":brief}
