from src.indic_benchmark.multi_model_eval import compare_models, scenario_breakdown


def test_model_comparison_requires_identical_sample_ids():
    reports = {
        "a": {"rows": [{"sample_id": "x"}], "trace_exact_match": 1.0,
              "tool_selection_accuracy": 1.0, "argument_exact_accuracy": 1.0,
              "failure_rate": 0.0, "mean_latency_seconds": 1.0,
              "p50_latency_seconds": 1.0, "p95_latency_seconds": 1.0},
        "b": {"rows": [{"sample_id": "x"}], "trace_exact_match": 0.5,
              "tool_selection_accuracy": 0.5, "argument_exact_accuracy": 0.5,
              "failure_rate": 0.0, "mean_latency_seconds": 2.0,
              "p50_latency_seconds": 2.0, "p95_latency_seconds": 2.0},
    }
    result = compare_models(reports)
    assert result["paired_sample_ids"] is True
    assert result["sample_count_per_model"] == {"a": 1, "b": 1}


def test_model_comparison_detects_unpaired_samples():
    reports = {
        "a": {"rows": [{"sample_id": "x"}]},
        "b": {"rows": [{"sample_id": "y"}]},
    }
    assert compare_models(reports)["paired_sample_ids"] is False


def test_scenario_breakdown_uses_dataset_annotations():
    rows = [{
        "sample_id": "s1", "status": "ok", "latency_seconds": 1,
        "metrics": {"trace_exact_match": 1, "tool_selection_accuracy": 1,
                    "argument_exact_accuracy": 1},
    }]
    samples = {"s1": {"interaction_type": "multi_turn", "task_category": "stateful",
                      "difficulty": "hard", "domain": "healthcare", "language": "hi",
                      "script": "Latin", "code_mix": "hi_en"}}
    result = scenario_breakdown(rows, samples)
    assert result["interaction_type"]["multi_turn"]["n"] == 1
    assert result["task_category"]["stateful"]["trace_exact_match"] == 1
    assert result["language_script"]["hi__Latin"]["n"] == 1
