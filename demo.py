"""End-to-end demo: stub model + real OpenMinion runtime + real tools.

Usage: python demo.py [--offline]
Real-model run: configure Portal/Ollama first (README), then
  BOUNTYSCOUT_CONFIG=~/.openminion/agents.json python demo.py --real
"""
import json, os, pathlib, subprocess, sys, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from bounty_scout.agent import build_agent, run_offline

SAMPLE = pathlib.Path(__file__).parent/"examples/cortensor-hackathon-5.txt"
# httpx (used by OpenMinion) rejects bracketed IPv6 entries in NO_PROXY
# ("Invalid port: ':1]'"); normalise before the runtime starts.
for _k in ("NO_PROXY","no_proxy"):
    if os.environ.get(_k): os.environ[_k]="localhost,127.0.0.1"

def main():
    text=SAMPLE.read_text()
    if "--offline" in sys.argv:
        print(json.dumps(run_offline("Cortensor Hackathon #5", text, 7, "brief.md"), indent=2)); return
    if "--real" not in sys.argv:
        from bounty_scout.stub_model import serve
        threading.Thread(target=serve, args=(8799,), daemon=True).start(); time.sleep(0.5)
        home=pathlib.Path("/tmp/bountyscout-home"); home.mkdir(exist_ok=True)
        env={**os.environ,"HOME":str(home),"OPENAI_API_KEY":"stub-local-only"}
        subprocess.run([sys.executable,"-m","openminion","setup","--provider","openai",
                        "--base-url","http://127.0.0.1:8799/v1","--model","stub-deterministic",
                        "--no-chat"], env=env, check=False, capture_output=True, text=True)
        os.environ["HOME"]=str(home); os.environ["OPENAI_API_KEY"]="stub-local-only"
    agent=build_agent(config_path=os.environ.get("BOUNTYSCOUT_CONFIG"))
    prompt=(f"hackathon_name=Cortensor Hackathon #5\ndays_available=7\n"
            f"Triage this hackathon:\n{text}")
    def approve(tool_name, args, approval_id):
        print(f"[approval gate] {tool_name} -> allow (demo operator)")
        return True
    result=agent.run(prompt, approval_callback=approve)
    print(getattr(result,"text",result))
    print("stats:", getattr(result,"stats",None))
    print("--- brief.md ---"); print(pathlib.Path("brief.md").read_text() if pathlib.Path("brief.md").exists() else "(not written)")

if __name__=="__main__": main()
