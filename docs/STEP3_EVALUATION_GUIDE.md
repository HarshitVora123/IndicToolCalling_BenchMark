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
