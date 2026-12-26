import json
from pathlib import Path
from src.indic_benchmark.run_gold_traces import run_case
ROOT=Path(__file__).resolve().parents[1]
def test_all_bound_gold_traces_execute():
    cases=[json.loads(x) for x in (ROOT/'data/gold/gold_traces_v0_1.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]
    assert len(cases)>=8
    results=[run_case(c) for c in cases]
    assert all(x['passed'] for x in results), results
