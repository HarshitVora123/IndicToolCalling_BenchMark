from src.indic_benchmark.eval_runner import score


def test_exact_trace_scores_one():
    expected = [{"turn_id": 1, "tool_name": "lookup", "arguments": {"id": "A"}}]
    assert score(expected, expected)["trace_exact_match"] == 1


def test_wrong_tool_is_penalized():
    expected = [{"turn_id": 1, "tool_name": "lookup", "arguments": {"id": "A"}}]
    observed = [{"turn_id": 1, "tool_name": "search", "arguments": {"id": "A"}}]
    result = score(expected, observed)
    assert result["tool_selection_accuracy"] == 0
    assert result["argument_exact_accuracy"] == 0
    assert result["trace_exact_match"] == 0


def test_wrong_arguments_preserve_tool_selection_only():
    expected = [{"turn_id": 1, "tool_name": "lookup", "arguments": {"id": "A"}}]
    observed = [{"turn_id": 1, "tool_name": "lookup", "arguments": {"id": "B"}}]
    result = score(expected, observed)
    assert result["tool_selection_accuracy"] == 1
    assert result["argument_exact_accuracy"] == 0


def test_missing_call_is_penalized():
    expected = [{"turn_id": 1, "tool_name": "lookup", "arguments": {"id": "A"}}]
    result = score(expected, [])
    assert result["tool_selection_accuracy"] == 0
    assert result["missing_calls"] == 1


def test_extra_call_is_penalized():
    observed = [{"turn_id": 1, "tool_name": "lookup", "arguments": {"id": "A"}}]
    result = score([], observed)
    assert result["tool_selection_accuracy"] == 0
    assert result["extra_calls"] == 1


def test_correct_no_tool_scores_one():
    result = score([], [])
    assert result["tool_selection_accuracy"] == 1
    assert result["argument_exact_accuracy"] == 1
    assert result["trace_exact_match"] == 1
    assert result["correct_no_tool"] is True


def test_wrong_turn_is_not_a_match():
    expected = [{"turn_id": 1, "tool_name": "lookup", "arguments": {"id": "A"}}]
    observed = [{"turn_id": 2, "tool_name": "lookup", "arguments": {"id": "A"}}]
    result = score(expected, observed)
    assert result["tool_selection_accuracy"] == 0
    assert result["argument_exact_accuracy"] == 0
