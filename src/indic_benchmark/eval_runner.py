"""Native Indic benchmark runner; OpenAI-compatible tool-calling API adapter."""
from __future__ import annotations
import argparse, json, os, time
from pathlib import Path
from collections import defaultdict
from tools.railways.executor import execute_tool as rail_exec
from tools.healthcare.executor import HealthcareEnvironment

ROOT=Path(__file__).resolve().parents[2]

def load_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]

def load_tools(domain):
    p=ROOT/"schemas"/("railways_tools.openai.json" if domain=="indian_railways" else "healthcare_tools.openai.json")
    return json.loads(p.read_text(encoding="utf-8"))

def make_executor(domain):
    if domain=="healthcare":
        env=HealthcareEnvironment()
        return env.execute, env.reset
    return rail_exec, lambda: None

def run_sample(sample, client, model, max_tool_rounds=8):
    tools=load_tools(sample["domain"])
    execute, reset=make_executor(sample["domain"])
    reset()
    messages=[{"role":"system","content":"You are a tool-using assistant. Use tools only when needed. Ask a concise clarification when required information is missing. Do not invent tool results. For urgent medical emergencies, do not use routine booking tools; advise seeking emergency services."}]
    observed=[]
    started=time.perf_counter()
    for user_turn in sample["user_turns"]:
        messages.append({"role":"user","content":user_turn["utterance"]})
        for _ in range(max_tool_rounds):
            response=client.chat.completions.create(
                model=model, messages=messages, tools=tools, tool_choice="auto",
                temperature=0, parallel_tool_calls=True)
            msg=response.choices[0].message
            tool_calls=getattr(msg,"tool_calls",None) or []
            if not tool_calls:
                messages.append({"role":"assistant","content":msg.content or ""})
                break
            messages.append({"role":"assistant","content":msg.content or "", "tool_calls":[
                {"id":c.id,"type":"function","function":{"name":c.function.name,"arguments":c.function.arguments}} for c in tool_calls]})
            for c in tool_calls:
                try: args=json.loads(c.function.arguments or "{}")
                except json.JSONDecodeError: args={"__parse_error__":c.function.arguments}
                observed.append({"turn_id":user_turn["turn_id"],"tool_name":c.function.name,"arguments":args})
                result=execute(c.function.name,args)
                messages.append({"role":"tool","tool_call_id":c.id,"content":json.dumps(result,ensure_ascii=False,default=str)})
        else:
            raise RuntimeError("Maximum tool rounds exceeded")
    return observed, time.perf_counter()-started

def score(expected, observed):
    # Ordered exact trace scoring. Argument exactness is separately measured.
    n=max(len(expected),len(observed),1)
    tool_ok=0; args_ok=0; exact=0
    for i,e in enumerate(expected):
        if i<len(observed):
            o=observed[i]
            if e["tool_name"]==o["tool_name"] and e.get("turn_id",1)==o.get("turn_id",1): tool_ok+=1
            if e["tool_name"]==o["tool_name"] and e["arguments"]==o["arguments"] and e.get("turn_id",1)==o.get("turn_id",1) and e.get("turn_id",1)==o.get("turn_id",1): args_ok+=1
    exact=int(len(expected)==len(observed) and all(
        e["tool_name"]==o["tool_name"] and e["arguments"]==o["arguments"] and e.get("turn_id",1)==o.get("turn_id",1)
        for e,o in zip(expected,observed)))
    return {"tool_selection_accuracy":tool_ok/n,"argument_exact_accuracy":args_ok/n,
            "trace_exact_match":exact,"expected_calls":len(expected),"observed_calls":len(observed)}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--dataset",default="data/splits/test.jsonl")
    ap.add_argument("--model",required=True)
    ap.add_argument("--base-url",default=os.getenv("OPENAI_BASE_URL"))
    ap.add_argument("--api-key",default=os.getenv("OPENAI_API_KEY","EMPTY"))
    ap.add_argument("--limit",type=int,default=0)
    ap.add_argument("--output",default="reports/evaluation_latest.json")
    args=ap.parse_args()
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("Install runtime dependency: pip install -r requirements.txt") from exc
    client=OpenAI(api_key=args.api_key,base_url=args.base_url) if args.base_url else OpenAI(api_key=args.api_key)
    samples=load_jsonl(ROOT/args.dataset)
    if args.limit: samples=samples[:args.limit]
    rows=[]
    for s in samples:
        expected=s.get("expected_trace",[])
        try:
            observed,lat=run_sample(s,client,args.model)
            m=score(expected,observed)
            rows.append({"sample_id":s["sample_id"],"canonical_task_id":s["canonical_task_id"],"domain":s["domain"],
                         "language":s["language"],"script":s["script"],"latency_seconds":lat,
                         "metrics":m,"observed_trace":observed,"status":"ok"})
        except Exception as e:
            rows.append({"sample_id":s["sample_id"],"canonical_task_id":s["canonical_task_id"],"domain":s["domain"],
                         "language":s["language"],"status":"error","error":repr(e)})
    ok=[r for r in rows if r["status"]=="ok"]
    summary={"model":args.model,"n":len(rows),"successful_requests":len(ok),
             "trace_exact_match":sum(r["metrics"]["trace_exact_match"] for r in ok)/max(len(ok),1),
             "tool_selection_accuracy":sum(r["metrics"]["tool_selection_accuracy"] for r in ok)/max(len(ok),1),
             "argument_exact_accuracy":sum(r["metrics"]["argument_exact_accuracy"] for r in ok)/max(len(ok),1),
             "mean_latency_seconds":sum(r["latency_seconds"] for r in ok)/max(len(ok),1),
             "by_domain":{},"by_language":{},"rows":rows}
    for key in ("domain","language"):
        groups=defaultdict(list)
        for r in ok: groups[r[key]].append(r)
        summary["by_domain" if key=="domain" else "by_language"]={
            k:{"n":len(v),"trace_exact_match":sum(x["metrics"]["trace_exact_match"] for x in v)/len(v),
               "tool_selection_accuracy":sum(x["metrics"]["tool_selection_accuracy"] for x in v)/len(v),
               "argument_exact_accuracy":sum(x["metrics"]["argument_exact_accuracy"] for x in v)/len(v)}
            for k,v in groups.items()}
    out=ROOT/args.output; out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k!="rows"},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
