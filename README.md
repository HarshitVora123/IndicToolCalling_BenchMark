# Indic Multidomain Tool-Calling Benchmark — foundation

Milestone 2A foundation for a multilingual (English, Hindi, Marathi) tool-calling benchmark across Indian Railways and synthetic Healthcare.

## Important status
The original Railways v0.1 files are preserved under `legacy/` and its dataset is copied to `data/raw/`. The current prototype includes 40 canonical tasks, 40 executable gold traces, 160 multilingual draft records, deterministic mock executors for both domains, grouped data splits and an early LLM evaluation harness. This is **not a release-ready benchmark**: all 160 multilingual records still require native-speaker review.

## Setup

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
pytest -q
```

## Layout
- `legacy/`: untouched v0.1 source snapshot.
- `data/raw/`: copied original Railways JSONL.
- `schemas/dataset_record.schema.json`: shared v1 record contract draft.
- `schemas/*tools.openai.json`: domain-specific tool definitions.
- `configs/`: domain toolset manifests.
- `mock_db/`: synthetic domain fixtures.
- `tools/railways/`: copied existing executor.
- `tools/healthcare/`: reserved for the deterministic mock executor in Milestone 2B.

## Dataset contract notes
Each language realization is a separate sample linked by `canonical_task_id` and optionally `variant_group_id`. Multi-turn tasks use `user_turns` and an ordered `expected_trace`; `depends_on_call_ids` represents dependencies. `expected_outcome` records task-level success conditions independently of exact wording.

## Safety and provenance
Healthcare fixtures must be fictional. Do not add real patient information or connect production healthcare systems. Public MCP servers may inform tool inventory and schema design but are not runtime dependencies. Record source URL and license for adapted material.

## Next milestone
Milestone 2B: expand both domains' canonical task bank and implement deterministic stateful mock executors.


## Milestone 2B: canonical task engineering (v0.2 draft)

The `data/canonical/task_bank_v0_2.jsonl` file contains 40 canonical scenario specifications (20 per domain). These are scenario definitions, not yet validated gold traces or multilingual samples. Healthcare fixtures and `tools/healthcare/executor.py` are entirely synthetic and deterministic. The executor supports booking, cancellation and rescheduling state transitions. Run `python -m pytest -q` to execute foundation and Milestone 2B tests.

Railways v0.1 remains preserved under `legacy/`; the active executor now loads `mock_db/railways.json`.

## Milestone 2C foundation: multilingual authoring and validation

The first multilingual pipeline component is deliberately a **review queue**, not automatic translation. Run:

```bash
python -m src.indic_benchmark.build_review_queue
```

This creates 160 rows (40 canonical tasks × English, Hindi-Devanagari, Hindi-Latin/code-mix, Marathi-Devanagari) in `data/work/language_review_queue.csv`. Fill `utterance` with a natural-language realization and update `review_status` after native review. The queue retains canonical task IDs and expected tool sequence so language variants remain aligned. No machine-generated translation is silently treated as gold data.

Validate normalized dataset JSONL records with:

```bash
python -m src.indic_benchmark.validate_dataset data/processed/benchmark_v1.jsonl
```

The validator expects the shared schema in `schemas/dataset_record.schema.json`. The legacy v0.1 records use a different schema and must be migrated before this validator can accept them.

## Master project handover

Read `docs/MASTER_PROJECT_CONTEXT_AND_HANDOVER.md` (or the accompanying DOCX) before continuing in another chat. It records the frozen objective/scope, verified repository inventory, exact implementation status, constraints, acceptance criteria and next work plan.

## Multilingual draft dataset (v1 draft)

A 160-record draft is available at `data/processed/indic_multidomain_v1_draft.jsonl`: four linked variants per canonical task (English, Hindi Devanagari, Roman Hindi/Hinglish, Marathi). These are draft human-authored renderings and all remain `needs_native_review`; do not treat them as approved benchmark gold data.

Validate the record schema and cross-language alignment from the repository root:

```bash
PYTHONPATH=. python -m src.indic_benchmark.validate_dataset data/processed/indic_multidomain_v1_draft.jsonl
PYTHONPATH=. python -m src.indic_benchmark.validate_multilingual
PYTHONPATH=. pytest -q
```

See `docs/MASTER_PROJECT_CONTEXT_AND_HANDOVER.md` for the current evidence boundary, known setup caveat and exact remaining actions.

## Step 2 QA and Step 3 evaluation

```bash
python src/indic_benchmark/validate_dataset.py data/processed/indic_multidomain_v1_draft.jsonl
python src/indic_benchmark/validate_multilingual.py data/processed/indic_multidomain_v1_draft.jsonl
python src/indic_benchmark/run_gold_traces.py
python src/indic_benchmark/make_splits.py
python src/indic_benchmark/release_gate.py
pytest -q
```

Native review is mandatory; the release gate intentionally fails until all records are approved by actual reviewers. See `docs/STEP3_EVALUATION_GUIDE.md` for Qwen3/vLLM setup and model evaluation commands. No model scores are included until a real inference endpoint is configured and run.


## Current project status (2026-12-26)

This repository has progressed beyond the original foundation scaffold:
- 40 canonical tasks (20 Railways, 20 synthetic Healthcare).
- 40 executable English gold traces; committed report records 40/40 passed.
- 160 multilingual draft records across English, Hindi-Devanagari, Hindi-Latin/Hinglish and Marathi-Devanagari.
- Grouped splits: 112 train, 24 dev, 24 test records; variants of one canonical task stay together.
- Native-speaker review is still pending for all 160 records. The dataset is **not release-ready**.
- Qwen3 1.7B has an owner-supplied exploratory Ollama run on all 24 test records: 58.33% trace exact match, 83.33% tool selection, 67.71% exact arguments, 104.20s mean latency. This was generated by the pre-hardening evaluator and is provisional; see the master handover and Step 3 guide.

The evaluator now has explicit no-tool scoring, failure reporting, deterministic filters/shuffling, cross-tab metrics and latency percentiles. It does not yet score final-state invariants, answer quality, clarification precision/recall or token/cost metrics.

For the current source of truth and exact limitations, read `docs/MASTER_PROJECT_CONTEXT_AND_HANDOVER.md`.


### Multi-model evaluation

A paired multi-model runner is available at `src/indic_benchmark/multi_model_eval.py`. See [Step 3 evaluation guide](docs/STEP3_EVALUATION_GUIDE.md) for endpoint configuration, environment variables, commands, scenario slices and current metric limitations.
