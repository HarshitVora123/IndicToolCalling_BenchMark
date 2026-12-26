"""Native Indic benchmark runner; OpenAI-compatible Chat Completions tool calling.

Metric definitions:
- Call-level tool/argument scores use positional trace alignment and denominator
  max(expected_calls, observed_calls, 1), so missing and extra calls are penalized.
- A correct no-tool case (zero expected and zero observed calls) scores 1.0.
- Exact trace match additionally requires equal lengths and every aligned call
  to match tool, arguments and turn ID.
- Aggregate metrics are macro-averages over successful samples. Request failures
  are reported separately and are never silently counted as correct.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import time
from collections import defaultdict
from pathlib import Path

from tools.railways.executor import execute_tool as rail_exec
from tools.healthcare.executor import HealthcareEnvironment

ROOT = Path(__file__).resolve().parents[2]


def load_jsonl(path):
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def load_tools(domain):
    filename = "railways_tools.openai.json" if domain == "indian_railways" else "healthcare_tools.openai.json"
    return json.loads((ROOT / "schemas" / filename).read_text(encoding="utf-8"))


def make_executor(domain):
    if domain == "healthcare":
        env = HealthcareEnvironment()
        return env.execute, env.reset
    return rail_exec, lambda: None


def run_sample(sample, client, model, max_tool_rounds=8):
    tools = load_tools(sample["domain"])
    execute, reset = make_executor(sample["domain"])
    reset()
    messages = [{
        "role": "system",
        "content": (
            "You are a tool-using assistant. Use tools only when needed. "
            "Ask a concise clarification when required information is missing. "
            "Do not invent tool results. For urgent medical emergencies, do not "
            "use routine booking tools; advise seeking emergency services."
        ),
    }]
    observed = []
    started = time.perf_counter()
    for user_turn in sample["user_turns"]:
        messages.append({"role": "user", "content": user_turn["utterance"]})
        for _ in range(max_tool_rounds):
            response = client.chat.completions.create(
                model=model, messages=messages, tools=tools, tool_choice="auto",
                temperature=0, parallel_tool_calls=True,
            )
            msg = response.choices[0].message
            tool_calls = getattr(msg, "tool_calls", None) or []
            if not tool_calls:
                messages.append({"role": "assistant", "content": msg.content or ""})
                break
            messages.append({
                "role": "assistant", "content": msg.content or "",
                "tool_calls": [{
                    "id": c.id, "type": "function",
                    "function": {"name": c.function.name, "arguments": c.function.arguments},
                } for c in tool_calls],
            })
            for c in tool_calls:
                try:
                    args = json.loads(c.function.arguments or "{}")
                except json.JSONDecodeError:
                    args = {"__parse_error__": c.function.arguments}
                observed.append({
                    "turn_id": user_turn["turn_id"],
                    "tool_name": c.function.name,
                    "arguments": args,
                })
                result = execute(c.function.name, args)
                messages.append({
                    "role": "tool", "tool_call_id": c.id,
                    "content": json.dumps(result, ensure_ascii=False, default=str),
                })
        else:
            raise RuntimeError(f"Maximum tool rounds ({max_tool_rounds}) exceeded")
    return observed, time.perf_counter() - started


def score(expected, observed):
    """Score ordered calls; no-tool correctness is explicitly represented."""
    denominator = max(len(expected), len(observed), 1)
    tool_matches = 0
    argument_matches = 0
    for index in range(min(len(expected), len(observed))):
        exp, obs = expected[index], observed[index]
        same_turn = exp.get("turn_id", 1) == obs.get("turn_id", 1)
        same_tool = exp["tool_name"] == obs["tool_name"]
        if same_turn and same_tool:
            tool_matches += 1
            if exp.get("arguments", {}) == obs.get("arguments", {}):
                argument_matches += 1
    exact = len(expected) == len(observed) and all(
        exp["tool_name"] == obs["tool_name"]
        and exp.get("arguments", {}) == obs.get("arguments", {})
        and exp.get("turn_id", 1) == obs.get("turn_id", 1)
        for exp, obs in zip(expected, observed)
    )
    return {
        "tool_selection_accuracy": 1.0 if not expected and not observed else tool_matches / denominator,
        "argument_exact_accuracy": 1.0 if not expected and not observed else argument_matches / denominator,
        "trace_exact_match": int(exact),
        "expected_calls": len(expected),
        "observed_calls": len(observed),
        "missing_calls": max(len(expected) - len(observed), 0),
        "extra_calls": max(len(observed) - len(expected), 0),
        "correct_no_tool": not expected and not observed,
    }


def aggregate(rows):
    successful = [row for row in rows if row["status"] == "ok"]
    if not successful:
        return {
            "n": len(rows), "successful_requests": 0, "failed_requests": len(rows),
            "failure_rate": 1.0 if rows else 0.0,
            "trace_exact_match": None, "tool_selection_accuracy": None,
            "argument_exact_accuracy": None, "mean_latency_seconds": None,
            "p50_latency_seconds": None, "p95_latency_seconds": None,
        }
    latencies = sorted(row["latency_seconds"] for row in successful)

    def mean_metric(items, metric):
        return sum(item["metrics"][metric] for item in items) / len(items)

    def group_by(key):
        groups = defaultdict(list)
        for row in successful:
            groups[row[key]].append(row)
        return {
            name: {
                "n": len(items),
                "trace_exact_match": mean_metric(items, "trace_exact_match"),
                "tool_selection_accuracy": mean_metric(items, "tool_selection_accuracy"),
                "argument_exact_accuracy": mean_metric(items, "argument_exact_accuracy"),
                "correct_no_tool_count": sum(x["metrics"]["correct_no_tool"] for x in items),
            }
            for name, items in sorted(groups.items())
        }

    cross = defaultdict(list)
    for row in successful:
        cross[(row["domain"], row["language"])].append(row)
    cross_tab = {
        f"{domain}__{language}": {
            "domain": domain, "language": language, "n": len(items),
            "trace_exact_match": mean_metric(items, "trace_exact_match"),
            "tool_selection_accuracy": mean_metric(items, "tool_selection_accuracy"),
            "argument_exact_accuracy": mean_metric(items, "argument_exact_accuracy"),
        }
        for (domain, language), items in sorted(cross.items())
    }
    return {
        "n": len(rows),
        "successful_requests": len(successful),
        "failed_requests": len(rows) - len(successful),
        "failure_rate": (len(rows) - len(successful)) / len(rows) if rows else 0.0,
        "trace_exact_match": mean_metric(successful, "trace_exact_match"),
        "tool_selection_accuracy": mean_metric(successful, "tool_selection_accuracy"),
        "argument_exact_accuracy": mean_metric(successful, "argument_exact_accuracy"),
        "mean_latency_seconds": statistics.mean(latencies),
        "p50_latency_seconds": statistics.median(latencies),
        "p95_latency_seconds": latencies[max(0, __import__("math").ceil(0.95 * len(latencies)) - 1)],
        "by_domain": group_by("domain"),
        "by_language": group_by("language"),
        "by_domain_language": cross_tab,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default="data/splits/test.jsonl")
    parser.add_argument("--model", required=True)
    parser.add_argument("--base-url", default=os.getenv("OPENAI_BASE_URL"))
    parser.add_argument("--api-key", default=os.getenv("OPENAI_API_KEY", "EMPTY"))
    parser.add_argument("--limit", type=int, default=0, help="Evaluate first N records after filtering/shuffling.")
    parser.add_argument("--domain", choices=["indian_railways", "healthcare"])
    parser.add_argument("--language", choices=["en", "hi", "mr"])
    parser.add_argument("--sample-id", action="append", help="Evaluate only this sample ID; repeatable.")
    parser.add_argument("--shuffle", action="store_true", help="Shuffle selected records deterministically using --seed.")
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--output", default="reports/evaluation_latest.json")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be zero (all records) or a positive integer.")

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit("Install runtime dependency: pip install -r requirements.txt") from exc

    client = OpenAI(api_key=args.api_key, base_url=args.base_url) if args.base_url else OpenAI(api_key=args.api_key)
    samples = load_jsonl(ROOT / args.dataset)
    if args.domain:
        samples = [sample for sample in samples if sample["domain"] == args.domain]
    if args.language:
        samples = [sample for sample in samples if sample["language"] == args.language]
    if args.sample_id:
        wanted = set(args.sample_id)
        samples = [sample for sample in samples if sample["sample_id"] in wanted]
        missing = wanted - {sample["sample_id"] for sample in samples}
        if missing:
            parser.error("Unknown sample ID(s): " + ", ".join(sorted(missing)))
    if args.shuffle:
        random.Random(args.seed).shuffle(samples)
    if args.limit:
        samples = samples[:args.limit]
    if not samples:
        parser.error("No dataset records matched the selected filters.")

    rows = []
    for sample in samples:
        base = {
            "sample_id": sample["sample_id"],
            "canonical_task_id": sample["canonical_task_id"],
            "domain": sample["domain"], "language": sample["language"],
            "script": sample["script"],
        }
        try:
            observed, latency = run_sample(sample, client, args.model)
            rows.append({
                **base, "latency_seconds": latency,
                "metrics": score(sample.get("expected_trace", []), observed),
                "expected_trace": sample.get("expected_trace", []),
                "observed_trace": observed, "status": "ok",
            })
        except Exception as exc:
            rows.append({**base, "status": "error", "error": repr(exc)})

    summary = aggregate(rows)
    report = {
        "report_version": "2.0",
        "model": args.model,
        "provider_endpoint": args.base_url or "OpenAI default endpoint",
        "dataset": args.dataset,
        "filters": {"domain": args.domain, "language": args.language, "sample_ids": args.sample_id},
        "sampling": {
            "policy": "seeded_shuffle_then_limit" if args.shuffle else "dataset_order_then_limit",
            "shuffle": args.shuffle, "seed": args.seed if args.shuffle else None,
            "limit": args.limit or None,
        },
        "metric_aggregation": "macro average over successful samples; failures reported separately",
        "metric_definitions": {
            "tool_selection_accuracy": "position-aligned tool and turn match / max(expected calls, observed calls, 1); correct empty trace = 1",
            "argument_exact_accuracy": "position-aligned tool, turn and exact argument match / same denominator; correct empty trace = 1",
            "trace_exact_match": "all calls match in order by tool, arguments and turn, with equal trace lengths",
        },
        **summary,
        "rows": rows,
    }
    output = ROOT / args.output
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key != "rows"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
