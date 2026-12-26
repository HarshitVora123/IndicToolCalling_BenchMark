"""Validate canonical-task coverage and basic gold-trace/tool consistency."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def load(path): return [json.loads(x) for x in (ROOT/path).read_text(encoding='utf-8').splitlines() if x.strip()]
def validate():
 tasks=load(Path('data/canonical/task_bank_v0_2.jsonl')); gold=load(Path('data/gold/gold_traces_v0_1.jsonl'))
 errors=[]; task_ids={x['task_id'] for x in tasks}; gold_ids=[x['canonical_task_id'] for x in gold]
 if len(tasks)!=40: errors.append(f'Expected 40 canonical tasks, found {len(tasks)}')
 if len(gold)!=40: errors.append(f'Expected 40 gold traces, found {len(gold)}')
 if set(gold_ids)!=task_ids: errors.append(f'Gold coverage mismatch: missing={sorted(task_ids-set(gold_ids))}, extra={sorted(set(gold_ids)-task_ids)}')
 if len(gold_ids)!=len(set(gold_ids)): errors.append('Duplicate canonical_task_id in gold traces')
 for g in gold:
  if g['domain'] not in {'railways','healthcare'}: errors.append(f"{g['sample_id']}: invalid domain")
  if not g.get('turns'): errors.append(f"{g['sample_id']}: no turns")
  for t in g['turns']:
   if not isinstance(t.get('calls'),list): errors.append(f"{g['sample_id']}: calls must be a list")
   for c in t.get('calls',[]):
    if not c.get('tool_name') or not isinstance(c.get('arguments'),dict): errors.append(f"{g['sample_id']}: malformed call")
 return errors
if __name__=='__main__':
 e=validate(); print('Gold coverage validation:', 'PASS' if not e else 'FAIL'); [print('-',x) for x in e]; raise SystemExit(bool(e))
