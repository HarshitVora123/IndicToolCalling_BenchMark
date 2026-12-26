import json
from pathlib import Path
from src.indic_benchmark.validate_multilingual import validate

def test_multilingual_dataset_alignment():
    n,g,errors=validate(Path('data/processed/indic_multidomain_v1_draft.jsonl'))
    assert n==160 and g==40 and errors==[]

def test_healthcare_emergency_is_no_tool():
    rows=[json.loads(x) for x in open('data/processed/indic_multidomain_v1_draft.jsonl',encoding='utf-8')]
    emergency=[r for r in rows if r['canonical_task_id']=='HE-015']
    assert len(emergency)==4
    assert all(r['expected_trace']==[] for r in emergency)
    assert all(r['user_turns'][0]['expected_response_mode']=='no_tool' for r in emergency)
