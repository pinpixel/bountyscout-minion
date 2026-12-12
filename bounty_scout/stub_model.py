"""Deterministic OpenAI-compatible stub model for $0 demos/CI.

NOT a real LLM and never presented as one. It speaks just enough of the
chat-completions tool-calling protocol for the unmodified OpenMinion
runtime to execute its real tool loop, session handling and streaming
against a local endpoint. Swap in Cortensor Portal / Ollama / any
OpenAI-compatible model for a real model-backed run (see README).
"""
import json, os, re, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class StubHandler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        self._send({"object":"list","data":[{"id":"stub-deterministic","object":"model"}]})
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
        msgs=body.get("messages",[])
        if os.environ.get("STUB_LOG"):
            with open(os.environ["STUB_LOG"],"a") as fh:
                fh.write(json.dumps({"tools":[ (t.get("function") or {}).get("name") for t in (body.get("tools") or [])],
                  "msgs":[{"role":m.get("role"),"name":m.get("name"),"content":str(m.get("content"))[:400]} for m in msgs]})+"\n")
        tool_results=[m for m in msgs if m.get("role")=="tool"]
        tools=body.get("tools") or []
        names=[t.get("function",{}).get("name") for t in tools]
        # Decide next tool call from conversation state (deterministic policy).
        # OpenMinion wraps tool results as {"status":..,"outputs":{"data":"<json>"}}
        # and does not set message name, so classify results by their keys.
        facts=scoring=None; brief_done=False
        for m in tool_results:
            try:
                payload=json.loads(m.get("content") or "{}")
                data=payload.get("outputs",{}).get("data",payload)
                if isinstance(data,str):
                    try: data=json.loads(data)
                    except Exception:
                        if "Bounty brief" in data: brief_done=True
                        continue
                if isinstance(data,dict) and "prizes_usd" in data: facts=data
                if isinstance(data,dict) and "verdict" in data and "score" in data: scoring=data
            except Exception: pass
        user_text="\n".join(str(m.get("content","")) for m in msgs if m.get("role")=="user")
        def call(name, args):
            return {"id":"chatcmpl-"+uuid.uuid4().hex[:12],"object":"chat.completion","model":"stub-deterministic",
              "choices":[{"index":0,"finish_reason":"tool_calls","message":{"role":"assistant","content":None,
                "tool_calls":[{"id":"call_"+uuid.uuid4().hex[:12],"type":"function",
                  "function":{"name":name,"arguments":json.dumps(args)}}]}}],
              "usage":{"prompt_tokens":10,"completion_tokens":10,"total_tokens":20}}
        def final(text):
            return {"id":"chatcmpl-"+uuid.uuid4().hex[:12],"object":"chat.completion","model":"stub-deterministic",
              "choices":[{"index":0,"finish_reason":"stop","message":{"role":"assistant","content":text}}],
              "usage":{"prompt_tokens":10,"completion_tokens":10,"total_tokens":20}}
        system_text=" ".join(str(m.get("content","")) for m in msgs if m.get("role")=="system")
        if "freshness-routing classifier" in system_text:
            self._send(final(json.dumps({"intent":"triage","domain":"hackathon",
                "time_sensitive":False,"needs_live_data":False,"needs_sources":False}))); return
        if names==["submit_output"] and brief_done:
            self._send(final(json.dumps({"answer":"Verdict: BUILD. Brief written to brief.md.",
                "confident_complete":{"complete":True,"reasoning":"All three tools executed."}}))); return
        if "extract_hackathon_facts" in names and facts is None:
            self._send(call("extract_hackathon_facts",{"text":user_text})); return
        if "score_hackathon" in names and scoring is None and facts is not None:
            days=7.0
            mm=re.search(r"days_available\s*=\s*([0-9.]+)", user_text)
            if mm: days=float(mm.group(1))
            self._send(call("score_hackathon",{"facts_json":json.dumps(facts),"days_available":days})); return
        if "write_brief" in names and not brief_done and scoring is not None:
            nm=re.search(r"hackathon_name\s*=\s*(.+)", user_text)
            self._send(call("write_brief",{"name":(nm.group(1).strip() if nm else "Hackathon"),
                "facts_json":json.dumps(facts or {}),"scoring_json":json.dumps(scoring),
                "out_path":"brief.md"})); return
        verdict=(scoring or {}).get("verdict","BUILD"); score=(scoring or {}).get("score",75)
        reasons="; ".join((scoring or {}).get("reasons",[])[:3])
        self._send(final(f"Verdict: {verdict} (feasibility {score}/100). {reasons} "
                         "Brief written to brief.md. [stub model: deterministic demo endpoint]\n"
                         '<confident_complete>{"complete": true}</confident_complete>'))
    def _send(self,obj):
        data=json.dumps(obj).encode()
        self.send_response(200); self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data))); self.end_headers(); self.wfile.write(data)

def serve(port=8799):
    ThreadingHTTPServer(("127.0.0.1",port), StubHandler).serve_forever()
if __name__=="__main__":
    import sys; serve(int(sys.argv[1]) if len(sys.argv)>1 else 8799)
