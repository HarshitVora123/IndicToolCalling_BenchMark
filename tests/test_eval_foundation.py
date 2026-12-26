import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from indic_benchmark.eval_runner import score

def test_exact_trace_score():
    exp=[{"tool_name":"search_doctors","arguments":{"specialty":"cardiology","city":"Pune"}}]
    assert score(exp,exp)["trace_exact_match"]==1

def test_wrong_argument_is_not_exact():
    exp=[{"tool_name":"search_doctors","arguments":{"specialty":"cardiology","city":"Pune"}}]
    obs=[{"tool_name":"search_doctors","arguments":{"specialty":"neurology","city":"Pune"}}]
    m=score(exp,obs)
    assert m["tool_selection_accuracy"]==1
    assert m["argument_exact_accuracy"]==0
    assert m["trace_exact_match"]==0

def test_extra_call_fails_exact_match():
    exp=[{"tool_name":"search_doctors","arguments":{"specialty":"cardiology","city":"Pune"}}]
    obs=exp+[{"tool_name":"get_doctor_details","arguments":{"doctor_id":"DOC-CAR-01"}}]
    assert score(exp,obs)["trace_exact_match"]==0
