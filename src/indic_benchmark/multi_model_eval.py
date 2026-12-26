"""Paired multi-model evaluation over one identical benchmark split.

Each model receives the same ordered sample IDs and isolated deterministic mock
state per sample. API credentials are read from environment variables, never
stored in this file or report.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import time
from collections import defaultdict
from pathlib import Path

from src.indic_benchmark.eval_runner import ROOT, aggregate, load_jsonl, run_sample, score


def load_model_configs(path: Path):
    configs = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(configs, list) or len(configs) < 2:
        raise ValueError("models config must be a JSON array containing at least two models")
    names = set()
    for item in configs:
        if not item.get("name") or not item.get("model"):
            raise ValueError("each model requires non-empty name and model")
        if item["name"] in names:
            raise ValueError(f"duplicate model name: {item['name']}")
        names.add(item["name"])
        item.setdefault("base_url", None)
        item.setdefault("api_key_env", "OPENAI_API_KEY")
    return configs


def scenario_breakdown(rows, samples_by_id):
    """Report results against dataset-authored scenario labels, not inferred labels."""
    groups = defaultdict(list)
    for row in rows:
        sample = samples_by_id[row["sample_id"]]
        keys = {
            "interaction_type": sample.get("interaction_type", "unspecified"),
            "task_category": sample.get("task_category", "unspecified"),
            "difficulty": sample.get("difficulty", "unspecified"),
            "domain": sample.get("domain", "unspecified"),
            "language_script": f"{sample.get('language', 'na')}__{sample.get('script', 'na')}",
            "code_mix": sample.get("code_mix", "unspecified"),
        }
        for dimension, value in keys.items():
            groups[(dimension, value)].append(row)
    result = {}
    for (dimension, value), items in sorted(groups.items()):
        valid = [x for x in items if x["status"] == "ok"]
        result.setdefault(dimension, {})[value] = {
            "n": len(items),
            "successful_requests": len(valid),
            "failure_rate": (len(items) - len(valid)) / len(items),
            "trace_exact_match": (
                statistics.mean(x["metrics"]["trace_exact_match"] for x in valid)
                if valid else None
            ),
            "tool_selection_accuracy": (
                statistics.mean(x["metrics"]["tool_selection_accuracy"] for x in valid)
                if valid else None
            ),
            "argument_exact_accuracy": (
                statistics.mean(x["metrics"]["argument_exact_accuracy"] for x in valid)
                if valid else None
            ),
        }
    return result


def compare_models(model_reports):
    """Paired comparison: every model must have the same evaluated sample IDs."""
    all_ids = {
        name: sorted(row["sample_id"] for row in report["rows"])
        for name, report in model_reports.items()
    }
    reference = next(iter(all_ids.values()))
    same = all(ids == reference for ids in all_ids.values())
    return {
        "paired_sample_ids": same,
        "sample_count_per_model": {name: len(ids) for name, ids in all_ids.items()},
        "models": {
            name: {
                "trace_exact_match": report["trace_exact_match"],
                "tool_selection_accuracy": report["tool_selection_accuracy"],
                "argument_exact_accuracy": report["argument_exact_accuracy"],
                "failure_rate": report["failure_rate"],
                "mean_latency_seconds": report["mean_latency_seconds"],
                "p50_latency_seconds": report["p50_latency_seconds"],
                "p95_latency_seconds": report["p95_latency_seconds"],
            }
            for name, report in model_reports.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models-config", required=True, help="JSON array of model endpoints")
    parser.add_argument("--dataset", default="data/splits/test.jsonl")
    parser.add_argument("--output", default="reports/multi_model_comparison.json")
    parser.add_argument("--domain", choices=["indian_railways", "healthcare"])
    parser.add_argument("--language", choices=["en", "hi", "mr"])
    parser.add_argument("--script", choices=["Latin", "Devanagari"])
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--max-tool-rounds", type=int, default=8)
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be zero or positive")

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("Install runtime dependency: pip install -r requirements.txt") from exc

    configs = load_model_configs(ROOT / args.models_config)
    samples = load_jsonl(ROOT / args.dataset)
    if args.domain:
        samples = [x for x in samples if x.get("domain") == args.domain]
    if args.language:
        samples = [x for x in samples if x.get("language") == args.language]
    if args.script:
        samples = [x for x in samples if x.get("script") == args.script]
    if args.limit:
        samples = samples[:args.limit]
    if not samples:
        parser.error("No dataset records matched the selected filters")

    ids = [x["sample_id"] for x in samples]
    if len(ids) != len(set(ids)):
        parser.error("Dataset contains duplicate sample_id values")
    samples_by_id = {x["sample_id"]: x for x in samples}

    reports = {}
    for config in configs:
        api_key = os.getenv(config["api_key_env"])
        if not api_key:
            parser.error(
                f"Missing API key environment variable {config['api_key_env']} "
                f"for model {config['name']}"
            )
        client = OpenAI(api_key=api_key, base_url=config.get("base_url"))
        rows = []
        for sample in samples:
            base = {
                "sample_id": sample["sample_id"],
                "canonical_task_id": sample["canonical_task_id"],
                "domain": sample["domain"],
                "language": sample["language"],
                "script": sample["script"],
                "interaction_type": sample.get("interaction_type"),
                "task_category": sample.get("task_category"),
            }
            try:
                observed, latency = run_sample(
                    sample, client, config["model"], max_tool_rounds=args.max_tool_rounds
                )
                rows.append({
                    **base,
                    "status": "ok",
                    "latency_seconds": latency,
                    "metrics": score(sample.get("expected_trace", []), observed),
                    "expected_trace": sample.get("expected_trace", []),
                    "observed_trace": observed,
                })
            except Exception as exc:
                rows.append({**base, "status": "error", "error": repr(exc)})

        summary = aggregate(rows)
        reports[config["name"]] = {
            "model": config["model"],
            "provider_endpoint": config.get("base_url") or "OpenAI default endpoint",
            "api_key_env": config["api_key_env"],
            "dataset": args.dataset,
            "evaluated_sample_ids": ids,
            **summary,
            "scenario_breakdown": scenario_breakdown(rows, samples_by_id),
            "rows": rows,
        }
        print(json.dumps({
            "model": config["name"],
            "n": summary["n"],
            "successful_requests": summary["successful_requests"],
            "trace_exact_match": summary["trace_exact_match"],
            "tool_selection_accuracy": summary["tool_selection_accuracy"],
            "argument_exact_accuracy": summary["argument_exact_accuracy"],
            "failure_rate": summary["failure_rate"],
        }, ensure_ascii=False))

    comparison = compare_models(reports)
    if not comparison["paired_sample_ids"]:
        raise RuntimeError("Internal error: models were not evaluated on identical sample IDs")
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "report_version": "1.0",
        "created_unix": time.time(),
        "dataset": args.dataset,
        "filters": {"domain": args.domain, "language": args.language, "script": args.script, "limit": args.limit or None},
        "paired_comparison": comparison,
        "model_reports": reports,
        "limitations": [
            "Tool-trace metrics are not equivalent to end-to-end task completion.",
            "Final-state assertions and response-mode/clarification quality are not scored by this runner.",
            "Only the supplied dataset split and its authored scenario labels are covered.",
            "Provider-specific APIs must expose OpenAI-compatible Chat Completions tool calling.",
        ],
    }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Comparison report written to {output}")


if __name__ == "__main__":
    main()
