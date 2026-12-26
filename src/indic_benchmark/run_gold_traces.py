"""Execute hand-authored gold traces against deterministic domain mocks."""
import argparse, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.railways.executor import execute_tool as rail_execute
from tools.healthcare.executor import HealthcareEnvironment

def get_path(obj, path):
    cur=obj
    for part in path.replace(']', '').replace('[','.').split('.'):
        if part: cur=cur[int(part)] if part.isdigit() else cur[part]
    return cur

def run_case(case):
    env=HealthcareEnvironment() if case['domain']=='healthcare' else None
    turns=[]; passed=True; errors=[]
    for turn in case['turns']:
        executed=[]
        for call in turn['calls']:
            if case['domain']=='healthcare': result=env.execute(call['tool_name'],call['arguments'])
            else: result=rail_execute(call['tool_name'],call['arguments'])
            executed.append({**call,'result':result})
        turns.append({'turn_id':turn['turn_id'],'calls':executed})
    output={'sample_id':case['sample_id'],'domain':case['domain'],'response_mode':case['response_mode'],'turns':turns}
    for assertion in case.get('assertions',[]):
        try: actual=get_path(output,assertion['path'])
        except (KeyError,IndexError,TypeError,ValueError) as exc:
            passed=False; errors.append(f"{assertion['path']}: missing ({exc})"); continue
        if actual != assertion['equals']:
            passed=False; errors.append(f"{assertion['path']}: expected {assertion['equals']!r}, got {actual!r}")
    return {'sample_id':case['sample_id'],'passed':passed,'errors':errors,'execution':output}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--input',default='data/gold/gold_traces_v0_1.jsonl'); ap.add_argument('--output',default='reports/gold_trace_run.json'); args=ap.parse_args()
    cases=[json.loads(x) for x in (ROOT/args.input).read_text(encoding='utf-8').splitlines() if x.strip()]
    results=[run_case(c) for c in cases]
    out=ROOT/args.output; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps({'total':len(results),'passed':sum(r['passed'] for r in results),'failed':sum(not r['passed'] for r in results),'results':results},indent=2,ensure_ascii=False),encoding='utf-8')
    print(f"Gold traces: {sum(r['passed'] for r in results)}/{len(results)} passed; report: {out.relative_to(ROOT)}")
    raise SystemExit(0 if all(r['passed'] for r in results) else 1)
if __name__=='__main__': main()
