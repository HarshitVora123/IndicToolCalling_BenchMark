# Step 3 — LLM evaluation engine

## Status
The native evaluation runner and deterministic split pipeline are implemented. No model benchmark has been run: this environment has no configured model endpoint/API key, and the OpenAI SDK is an install-time dependency.

## Model recommendation
1. Primary open-weight candidate: `Qwen/Qwen3-8B` served through vLLM. Qwen's official documentation describes tool calling and the Hermes-style call format; vLLM documents an OpenAI-compatible chat-completions server with tool calling. Check model card/license, VRAM and supported language quality before locking a release baseline.
2. Smaller smoke-test candidate: `Qwen/Qwen3-1.7B` through vLLM where compute is constrained. Treat it as a plumbing smoke test, not a quality baseline.
3. Hosted comparator: choose one provider model only after API access, cost ceiling and data-processing approval are confirmed. Use the same OpenAI-compatible adapter if supported.

Do not use a healthcare production API or real patient information. All tool execution remains local and synthetic.

## Run
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/indic_benchmark/make_splits.py
python src/indic_benchmark/eval_runner.py --model Qwen/Qwen3-8B --base-url http://localhost:8000/v1 --api-key EMPTY --dataset data/splits/test.jsonl
```

Serve Qwen3 with vLLM (GPU/VRAM dependent):
```bash
vllm serve Qwen/Qwen3-8B --enable-auto-tool-choice --tool-call-parser hermes
```

For a smaller smoke test, replace model name with `Qwen/Qwen3-1.7B` if supported by the installed vLLM/model revision.

## Metrics emitted
- tool selection accuracy (per expected call)
- exact argument accuracy (per expected call)
- exact ordered trace match (per sample)
- latency
- breakdown by domain and language

Future required metrics before publication:
- task completion / final-state invariants
- clarification precision/recall
- no-tool / irrelevance accuracy
- multi-turn success rate
- invalid-tool / invalid-argument rate
- cost per task and token counts
- confidence intervals and per-category sample counts

## Important limitations
- The current runner supports multi-turn user turns and tool-result loops, but the current dataset's expected traces are reference annotations; final-state assertions must be integrated into the scoring path before claiming end-to-end task success.
- The runner expects Chat Completions tool calls. Provider-specific parsing may be required for non-OpenAI-compatible APIs.
- Current exact-argument scoring is strict equality; add normalized semantic matching only as a separately reported metric, never replace exact scoring.
- Native-language review is still a hard release gate. Automated JSON/schema/alignment checks cannot certify naturalness or meaning.
- The 40-task dataset is a prototype benchmark slice, not yet statistically representative of all Indic tool-use.


## Actual local Qwen3 1.7B run (2026-12-26)

The project owner has run the current test split through Ollama's OpenAI-compatible endpoint:

```powershell
python -m src.indic_benchmark.eval_runner --model qwen3:1.7b --base-url http://localhost:11434/v1 --api-key ollama
```

Owner-supplied old-run result: 24/24 requests completed; trace exact match 58.33%; tool selection accuracy 83.33%; exact argument accuracy 67.71%; mean latency 104.20 seconds. Railways: 12 samples, 66.67% trace match; Healthcare: 12 samples, 50.00%. English: 6 samples, 66.67%; Hindi combined across Devanagari and Roman/Hinglish: 12 samples, 58.33%; Marathi: 6 samples, 50.00%.

A one-record smoke run on `RA-004-en-native` produced 100% on the three trace metrics at 62.92 seconds. Neither run is a publication-grade benchmark result: only 24 records/six canonical task groups are in the test split, native review is pending, and the old evaluator incorrectly scores correct no-tool cases as zero. Re-run using the hardened evaluator before comparing these numbers with future runs.

## Updated reporting behaviour

The hardened runner adds correct no-tool scoring, explicit missing/extra call counts, failure-rate reporting, deterministic filtering and optional seeded shuffling, domain × language cross-tabulation, latency percentiles, and metric/sampling metadata. It still does not score final-state invariants, natural-language answer quality, clarification precision/recall, token usage or inference cost. Those remain future requirements.

Example filters:

```powershell
# One domain
python -m src.indic_benchmark.eval_runner --model qwen3:1.7b --base-url http://localhost:11434/v1 --api-key ollama --domain healthcare

# One language
python -m src.indic_benchmark.eval_runner --model qwen3:1.7b --base-url http://localhost:11434/v1 --api-key ollama --language hi

# Reproducible shuffled 8-record pilot
python -m src.indic_benchmark.eval_runner --model qwen3:1.7b --base-url http://localhost:11434/v1 --api-key ollama --shuffle --seed 42 --limit 8
```


## Paired multi-model evaluation

Use `src/indic_benchmark/multi_model_eval.py` to run two or more models over the exact same selected records. Each sample gets a fresh deterministic mock environment per model. The report contains per-model results, paired sample IDs, and slices by the dataset-authored interaction type, task category, difficulty, domain, language/script and code-mix label.

1. Copy `configs/models.example.json` to `configs/models.local.json` and replace the second model's endpoint/model ID. Keep secrets out of JSON and Git.
2. Set each referenced API-key environment variable. For the Ollama example in PowerShell:

```powershell
$env:OLLAMA_API_KEY = "ollama"
$env:MODEL_TWO_API_KEY = "your-provider-key"
```

3. Run the complete test split for both models:

```powershell
python -m src.indic_benchmark.multi_model_eval --models-config configs/models.local.json --dataset data/splits/test.jsonl --output reports/multi_model_comparison.json
```

Optional filters: `--domain healthcare`, `--language hi`, `--script Latin`, and `--limit 4`. Do not use a limit for the full benchmark comparison. Use the same dataset path and filters for every model.

The runner uses the existing multi-turn tool-result loop, so calls are executed and subsequent user turns retain conversation history within a sample. Model runs are sequential to avoid provider rate-limit and local GPU contention. Failures are retained per sample and reported separately; they are not treated as correct predictions.

### Scenario coverage and interpretation

The report groups performance using scenario labels already present in each dataset record. It does not invent missing scenario labels or claim that a scenario was tested if the selected split contains no examples. Before describing the benchmark as comprehensive, inspect the report's `scenario_breakdown` and confirm that every required category has non-zero samples.

Important: this runner still evaluates tool traces, not complete task success. It does not yet execute the model's observed trace in an isolated environment and score `expected_outcome.final_state_assertions`; nor does it score whether a plain-text response was a correct clarification, a correct no-tool decision, or a correct final answer. It also does not calculate clarification precision/recall, token/cost metrics or confidence intervals. These are explicit next evaluation-engine tasks, not metrics to infer from trace accuracy.
