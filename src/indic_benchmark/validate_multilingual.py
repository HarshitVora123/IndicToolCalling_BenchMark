"""Cross-record checks for multilingual alignment and split leakage."""
import argparse, json
from collections import defaultdict
from pathlib import Path

EXPECTED={('en','Latin','none'),('hi','Devanagari','none'),('hi','Latin','hi_en'),('mr','Devanagari','none')}
def validate(path: Path):
    rows=[json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]
    errors=[]; groups=defaultdict(list); ids=set()
    for i,r in enumerate(rows,1):
        if r['sample_id'] in ids: errors.append(f'line {i}: duplicate sample_id {r["sample_id"]}')
        ids.add(r['sample_id']); groups[r['canonical_task_id']].append(r)
        if not r['user_turns'] or any(not t['utterance'].strip() for t in r['user_turns']): errors.append(f'line {i}: empty utterance')
        if r['interaction_type']=='multi_turn' and len(r['user_turns'])<2: errors.append(f'line {i}: multi_turn has fewer than two turns')
        if r['language']=='mr' and r['script']!='Devanagari': errors.append(f'line {i}: unexpected Marathi script')
        if r['language']=='hi' and r['script']=='Latin' and r['code_mix']!='hi_en': errors.append(f'line {i}: Roman Hindi must be tagged hi_en')
    for gid,rs in groups.items():
        got={(r['language'],r['script'],r['code_mix']) for r in rs}
        if got!=EXPECTED: errors.append(f'{gid}: variant set mismatch: {got}')
        if len(rs)!=4: errors.append(f'{gid}: expected 4 variants, got {len(rs)}')
        if len({r['split'] for r in rs})!=1: errors.append(f'{gid}: language variants leaked across splits')
        if len({len(r['user_turns']) for r in rs})!=1: errors.append(f'{gid}: turn count differs across variants')
        if len({r['expected_trace'].__repr__() for r in rs})!=1: errors.append(f'{gid}: expected tool trace differs across language variants')
        if len({r['domain'] for r in rs})!=1: errors.append(f'{gid}: domain mismatch')
    if len(groups)!=40: errors.append(f'expected 40 canonical tasks, got {len(groups)}')
    return len(rows),len(groups),errors

def main():
    p=argparse.ArgumentParser(); p.add_argument('dataset',nargs='?',default='data/processed/indic_multidomain_v1_draft.jsonl'); a=p.parse_args()
    n,g,e=validate(Path(a.dataset)); print(f'Records: {n}; canonical groups: {g}; errors: {len(e)}')
    for x in e: print(x)
    raise SystemExit(bool(e))
if __name__=='__main__': main()
