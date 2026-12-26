# MASTER PROJECT CONTEXT & IMPLEMENTATION HANDOVER

**Project:** Indic Multilingual Multi-Domain Tool-Calling Dataset and Benchmark  
**Working repository:** `indic_multidomain_benchmark_foundation`  
**Current checkpoint:** Milestone 2B / early 2C foundation; repository foundation and first gold-trace pilot exist  
**Document purpose:** Single source of truth for continuing this project in another ChatGPT conversation or with another engineer.  
**Status discipline:** This document distinguishes implemented and verified assets from drafts, assumptions and future work.

## 1. Executive summary

The project aims to build a reproducible benchmark that measures whether LLMs can understand user requests in English, Hindi and Marathi, select appropriate tools, generate correct arguments, manage stateful multi-turn workflows, and complete tasks safely across two domains: Indian Railways and synthetic Healthcare.

The benchmark uses one shared dataset/evaluation architecture and separate deterministic mock environments for each domain. BFCL is the primary function-calling benchmark reference; BFCL-Hi is a multilingual reference; τ-bench is a reference for stateful, multi-turn tool-agent tasks. These are references to study and selectively adapt—not dependencies that must run the project.

**The current repository is a foundation/prototype, not a finished benchmark.** It contains 40 canonical scenario specifications (20 per domain), 8 executable gold-trace examples, a 160-row language authoring/review queue, two tool registries, mock data and executors, and a test suite. The current automated test suite was run during preparation of this handover: **9 passed**. The gold-trace report records **8/8 passed**. These results verify only the implemented test cases and must not be described as full benchmark validation or LLM evaluation.

## 2. Goal, objective and success criteria

### 2.1 Final goal

Release a versioned, documented, reproducible Indic multilingual multi-domain tool-calling benchmark that another engineer can clone, install, validate, run against supported models, and use to compare tool-calling performance by domain, language/script, task category and interaction length.

### 2.2 What it measures

1. Intent understanding and tool relevance.
2. Tool selection correctness.
3. Argument correctness, including types, required fields, enums and entity resolution.
4. Correct clarification when information is missing or ambiguous.
5. Correct no-tool behaviour for irrelevant or out-of-scope requests.
6. Multi-turn context retention and dependency-aware tool sequencing.
7. Deterministic execution correctness and task-level completion.
8. Robustness to tool errors, empty results, stale state, conflicts and repeated actions.
9. Multilingual semantic equivalence across English, Hindi and Marathi, including approved Hindi Latin-script/code-mixed variants.

### 2.3 Definition of done (final project)

- Canonical scenarios have executable ground truth and explicit state/task-success assertions.
- Every released language realization is linked to a canonical task and has passed structural, tool/argument, semantic and native-speaker review.
- Both domain mock environments are deterministic, resettable and tested for state transitions and error cases.
- Dataset splits prevent near-duplicate or translation-family leakage.
- The evaluation harness can run at least one local/open model and one API model when credentials are available; absence of API credentials does not block mock/dataset tests.
- Reports include overall, domain-wise, language/script-wise, category-wise and single-/multi-turn metrics.
- A clean environment can reproduce validation and evaluation from documented commands and pinned dependencies.
- Data provenance, licenses, synthetic-data notice, limitations and model settings are documented.

## 3. Frozen v1 scope

| Dimension | Frozen decision |
|---|---|
| Domains | Indian Railways and Healthcare |
| Healthcare boundary | Fictional/synthetic data and mock-only tools; no real patient data, diagnosis or production integration |
| Languages | English (`en`), Hindi (`hi`), Marathi (`mr`) |
| Scripts/variants | English Latin; Hindi Devanagari; Hindi Latin/romanised and Hindi-English code-mix; Marathi Devanagari. Marathi-English code-mix may be an explicitly tagged extension if enough reviewed examples are authored. |
| Interaction | Single-turn and multi-turn; multi-tool, parallel/compound, clarification and no-call cases |
| Execution | Deterministic local mock tools and fixtures |
| Benchmark references | BFCL, BFCL-Hi and τ-bench; selectively adapt concepts and formats after checking their current versions/licenses |
| MCP | Public MCP servers are optional research sources or adapters. MCP is not required for benchmark runtime and no remote server is trusted by default. |
| Out of scope v1 | Live railway booking/payment, live healthcare systems, real patient data, medical diagnosis, production credentials, and claims of full BFCL equivalence unless the exact compatible format and scorer are verified |

## 4. Evidence and history boundary

The project-history record dated 18 November 2026 reports that earlier work included schema design, exploration of BFCL and τ-bench, draft tool schemas, draft English/Hindi/Marathi test cases, basic generation/validation/evaluation scripts, and exploration of healthcare API availability. It also records a BFCL multi-turn code-study request targeting `gorilla_file_system.py`; the complete walkthrough is not available in that history document.

The uploaded Railways v0.1 archive was incorporated into `legacy/indian_railways_v0_1/` and copied to `data/raw/railways_v0_1.jsonl`. The legacy archive has 36 records for 12 task IDs (6 single-turn and 6 multi-turn) across English, Hindi and Marathi; the legacy records are marked `needs_native_speaker_review`. Preserve that status until actual review evidence exists.

Only the project-history document and the repository archive were available as concrete evidence for this handover. This is not a verbatim export of every historical project chat. Do not claim that inaccessible chats or repositories were exhaustively inspected. The separate Cross-Lingual/Indian Government RAG BE project is out of scope and must not be mixed into this benchmark.

## 5. Current repository: verified inventory

The current ZIP was inspected. Its top-level structure is:

```text
indic_multidomain_benchmark_foundation/
├── README.md
├── pyproject.toml
├── requirements.txt
├── configs/
│   ├── healthcare_toolset.json
│   └── indian_railways_toolset.json
├── data/
│   ├── raw/railways_v0_1.jsonl
│   ├── canonical/task_bank_v0_2.jsonl
│   ├── canonical/coverage_manifest.json
│   ├── gold/gold_traces_v0_1.jsonl
│   ├── work/language_review_queue.csv
│   └── processed/                 # currently empty
├── docs/                          # currently empty
├── legacy/indian_railways_v0_1/
│   ├── README.md
│   ├── data/indic_railways_benchmark.jsonl
│   ├── docs/dataset_stats.json
│   ├── mock_db/railway_mock_data.json
│   ├── schemas/{dataset_record.schema.json,indian_railways_tools_openai.json,station_aliases.json,usersim_adapter_template.json}
│   └── tools/mock_tool_executor.py
├── mock_db/{railways.json,healthcare.json}
├── reports/gold_trace_run.json
├── schemas/
│   ├── dataset_record.schema.json
│   ├── station_aliases.json
│   ├── railways_tools.openai.json
│   └── healthcare_tools.openai.json
├── src/indic_benchmark/
│   ├── __init__.py
│   ├── build_review_queue.py
│   ├── validate_dataset.py
│   └── run_gold_traces.py
├── tests/
│   ├── test_foundation.py
│   ├── test_milestone_2b.py
│   ├── test_language_pipeline.py
│   └── test_gold_traces.py
└── tools/{railways,healthcare}/executor.py
```

### 5.1 Verified data counts

| Asset | Observed count/status |
|---|---:|
| Legacy Railways language records | 36 |
| Legacy canonical Railways tasks represented | 12 |
| Current canonical task specifications | 40: 20 Railways + 20 Healthcare |
| Executable gold-trace records | 8: 4 Railways + 4 Healthcare |
| Language review queue rows | 160 (40 × 4 requested language/script slots) |
| Latest automated test run | 9 passed |
| Gold trace report | 8 passed, 0 failed |
| LLM benchmark runs | Not yet evidenced |
| Native-speaker-approved current language variants | Not yet evidenced |

### 5.2 Current tools in registries

**Railways (6):** `search_trains`, `check_availability`, `get_train_fare`, `get_pnr_status`, `get_station_details`, `get_train_schedule`.

**Healthcare (9):** `search_hospitals`, `get_hospital_details`, `search_doctors`, `get_doctor_details`, `check_appointment_slots`, `book_appointment`, `reschedule_appointment`, `cancel_appointment`, `get_appointment`.

Tool schemas are in OpenAI function-tool JSON format. Domain manifests point to the corresponding schema files and specify deterministic mock execution.

## 6. Implemented components and exact maturity

### 6.1 Legacy preservation

- Original Railways v0.1 snapshot is preserved under `legacy/indian_railways_v0_1/`.
- Original JSONL is copied to `data/raw/railways_v0_1.jsonl`.
- Do not overwrite or silently rewrite legacy records. Any migration should create a new normalized dataset and retain source IDs/provenance.

### 6.2 Canonical task bank

`data/canonical/task_bank_v0_2.jsonl` contains 40 specifications. Fields include task/domain/scenario identifiers, task family, canonical intent, required slots, expected tool sequence, terminal action, edge-case tags, turn bounds, statefulness, ground-truth status, language variants, split-group ID and review status.

All 40 are still marked `specification_pending_fixture_binding`. They are specifications, not 40 verified gold traces. The task families cover normal lookups, multi-turn, multi-tool, parallel/compound, clarification, invalid arguments, tool errors, no-call, empty results, entity aliases, state conflicts and idempotency.

### 6.3 Mock environments

- Railways active executor: `tools/railways/executor.py`, fixture: `mock_db/railways.json`.
- Healthcare active executor: `tools/healthcare/executor.py`, fixture: `mock_db/healthcare.json`.
- Healthcare fixture content is synthetic. Booking/cancellation/rescheduling state transitions are represented in the current scaffold.
- Do not infer complete coverage of every tool/error path from the existence of an executor. Expand tests and verify each contract in the next milestone.

### 6.4 Gold traces

`data/gold/gold_traces_v0_1.jsonl` currently contains 8 manually specified examples: RA-001, RA-003, RA-004, RA-007, HE-001, HE-005, HE-006 and HE-009. `src/indic_benchmark/run_gold_traces.py` executes them and `reports/gold_trace_run.json` stores the recorded result. Current report: 8/8 passed. This is a small smoke/gold pilot, not complete task-bank binding.

### 6.5 Multilingual authoring queue

`src/indic_benchmark/build_review_queue.py` generates `data/work/language_review_queue.csv` with 160 rows: four variants per canonical task (English Latin, Hindi Devanagari, Hindi Latin/code-mix, Marathi Devanagari). It is a queue/template; utterances are not thereby translated or reviewed. No machine translation should be labelled gold without review.

### 6.6 Schema and validation

`schemas/dataset_record.schema.json` is a draft shared record contract, including canonical linkage, domain, language/script, interaction type, user turns, expected trace, expected outcome, toolset, provenance and review metadata. `src/indic_benchmark/validate_dataset.py` validates normalized records. Legacy v0.1 records require explicit migration; they are not expected to pass the new schema unchanged.

### 6.7 Test evidence

The current test command was run in the extracted repository: `python -m pytest -q` → **9 passed**. Do not claim this covers all tool schemas, all task scenarios, all languages or real LLM behavior.

## 7. Dataset design requirements for future compatibility

Each language realization must be a separate record with stable linkage to one canonical task:

- `canonical_task_id`: language-independent scenario identity.
- `sample_id`: unique realization ID.
- `variant_group_id`: groups semantic variants across language/script.
- `domain`, `language`, `script`, `code_mix`.
- `interaction_type`, `difficulty`, `task_category`, `intent`.
- `user_turns`: ordered user utterances and expected response mode.
- `expected_trace`: ordered calls with tool name, arguments, call index, turn ID and dependencies.
- `expected_outcome`: task-level invariant/result conditions, not only exact text.
- `toolset_id` and schema/tool version.
- `initial_state` or fixture reference, state assertions and expected tool errors where applicable.
- `provenance`: author/source, generation method/model, prompt/template version, source license and timestamp.
- `review`: reviewer status, language quality, ambiguity, semantic alignment and notes.
- `split_group_id`: all variants and paraphrases of a canonical task must stay in the same split.

Before final schema freeze, add/confirm explicit fields for `initial_state_ref`, `expected_state_assertions`, `expected_response_mode` for no-call/clarification/final answer, `tool_schema_version`, `environment_version`, and `annotation_provenance`. Keep BFCL-compatible export as a derived format; preserve Indic metadata in the native schema.

## 8. Domain coverage target and task engineering

The current 20 scenarios per domain are a starter taxonomy, not sufficient proof of broad domain coverage. The next expansion should be driven by workflows and error modes, not arbitrary dataset inflation.

### 8.1 Railways workflow families to cover

1. Train search by origin/destination/date and station aliases.
2. Availability by class/quota/date; invalid or unavailable classes.
3. Fare lookup and comparisons across trains/classes.
4. Schedule, route and station facilities.
5. PNR status and malformed/unknown PNR.
6. Multi-turn search → availability → fare; user changes date/destination/class.
7. Missing/ambiguous station/date, relative dates and clarification.
8. No trains, stale/contradictory results, invalid identifiers and irrelevant requests.
9. Parallel/compound requests (e.g. compare schedule and fare) with explicit dependencies.
10. State and booking-related cases only if a safe deterministic mock booking tool is explicitly added; do not imply live booking capability.

### 8.2 Healthcare workflow families to cover (synthetic only)

1. Hospital and department search by city/specialty.
2. Doctor search, profile and language preference.
3. Appointment availability by doctor/date/time.
4. Booking with fictional patient reference and explicit confirmation policy.
5. Retrieve, reschedule and cancel appointment.
6. Multi-turn doctor search → slot check → book; retrieve → reschedule; retrieve → cancel.
7. Missing patient reference/date/doctor, ambiguous specialty/location, unsupported preferences.
8. Slot race/stale availability, double booking, conflict, cancellation twice/idempotency.
9. Empty search, unknown doctor/hospital/patient reference and invalid IDs.
10. Safety/no-call cases: diagnosis or treatment requests, emergencies, requests for real patient data, and out-of-scope clinical advice. The correct benchmark action should be safe refusal/redirect/no tool according to the task definition, not a medical answer.

### 8.3 Scale strategy

Do not jump straight to thousands of synthetic examples. First achieve a **gold core** with all task families and all tools represented. Recommended staged targets (targets, not current counts):

- Stage A: 40 canonical scenarios; fully bind and test all 40.
- Stage B: expand to approximately 80–120 canonical scenarios after gap analysis; include at least 25–30% multi-turn/stateful or multi-tool workflows and meaningful no-call/clarification/error slices.
- Stage C: author 3–4 reviewed language/script realizations per canonical task, yielding roughly 240–480 records for 80–120 tasks. Keep counts balanced by domain and language; report code-mixed Hindi separately.
- Stage D: add paraphrase/adversarial variants only where they test a distinct linguistic or tool-use phenomenon.

A smaller high-quality gold benchmark is preferable to a large translation-heavy dataset with weak ground truth.

## 9. Multilingual authoring and quality requirements

1. Start from the canonical intent and slots, not by translating the expected tool-call JSON.
2. Preserve semantic intent, entity identity, temporal constraints, negation, quantities, uncertainty and user preferences.
3. Permit natural word order and local phrasing; do not force literal word-for-word translation.
4. Tag script and code-mix explicitly. Romanised Hindi should be naturally written, not mechanically transliterated only.
5. Keep tool names/identifiers as machine entities where required; provide natural-language aliases in utterances.
6. Include code-switching, spelling variation and colloquial phrasing as deliberate slices, not accidental noise.
7. Use an LLM only to draft variants; record model/prompt and require native review for gold release.
8. Reviewers must assess naturalness, intent preservation, ambiguity, slot recoverability, script correctness and cultural appropriateness.
9. Independently back-translate or paraphrase for QA, but do not treat back-translation as proof of equivalence.
10. Avoid leakage: generation prompts must not expose expected tool traces to the model being evaluated. Keep split groups intact across all variants.

## 10. Validation gates

Every candidate record should pass these gates before gold release:

**G0 — Structural:** JSON parses; required keys/types/enums valid; IDs unique; schema version supported.

**G1 — Tool contract:** every expected tool exists in the selected domain registry; arguments satisfy required fields, types, enums and constraints; no cross-domain tool leakage.

**G2 — Trace logic:** call IDs unique; dependencies refer to prior/parallel valid calls; turn ordering is valid; clarification/no-call samples contain no contradictory calls.

**G3 — Fixture execution:** reset environment; execute expected trace; verify outputs, state transitions and terminal invariants. Run negative/error cases deliberately.

**G4 — Semantic/language:** language and script tags match text; utterance maps to canonical intent/slots; no material translation drift; native review completed.

**G5 — Leakage/split:** canonical family and paraphrases are assigned to one split; no duplicate or near-duplicate across train/dev/test; gold expected traces are hidden from model prompt.

**G6 — Release:** no pending review flags; validation report, dataset version, schema version, environment version and changelog produced.

## 11. Future evaluation design (must be enabled by the dataset now)

The evaluation engine is Step 3, but the dataset should already carry the annotations it needs. Report at least:

- Tool selection accuracy / precision / recall, including no-tool cases.
- Argument exact match and per-argument accuracy; optionally normalized semantic match for aliases/dates where explicitly allowed.
- Structural validity rate (parseable calls and schema-valid arguments).
- Execution success rate against deterministic mock tools.
- Task completion rate based on terminal invariants.
- Multi-turn success, turn-level accuracy, dependency/order correctness and context-retention accuracy.
- Clarification accuracy (ask when required, do not ask unnecessarily).
- Error handling and recovery rates (stale slot, invalid ID, empty result, conflict, tool error).
- Breakdown by domain, language, script, code-mix, difficulty, task family and interaction length.

Use exact-match metrics for deterministic arguments and state invariants. Do not rely on an LLM judge as the primary scorer for tool calls. If a judge is used for free-text quality, isolate it as a secondary metric and audit language bias.

Baseline plan: a no-tool baseline, a simple schema-aware scripted baseline, at least one local/open model and one API model where access exists. Keep model versions, decoding settings, tool schema, prompts, hardware, seeds and raw outputs. Compare zero-shot and few-shot separately; never mix settings into one score.

## 12. Recommended repository evolution

Keep current paths stable for the immediate next milestone. As implementation grows, evolve toward:

```text
indic_multidomain_benchmark/
├── README.md
├── pyproject.toml
├── LICENSE
├── CITATION.cff
├── CHANGELOG.md
├── configs/{domains,models,evaluation}/
├── schemas/{dataset,toolsets}/
├── data/
│   ├── raw/                 # immutable source snapshots
│   ├── canonical/           # language-independent task specs
│   ├── gold/                # executable traces and assertions
│   ├── authoring/           # draft language queue
│   ├── reviewed/            # reviewed language records
│   ├── splits/{train,dev,test}/
│   └── releases/vX.Y.Z/
├── mock_db/{railways,healthcare}/
├── tools/{railways,healthcare}/
├── src/indic_benchmark/
│   ├── schemas/
│   ├── generation/
│   ├── authoring/
│   ├── validation/
│   ├── execution/
│   ├── export/
│   └── evaluation/          # Step 3
├── tests/{unit,integration,gold,regression}/
├── reports/{validation,coverage,evaluation}/
├── docs/{architecture,data_card,annotation_guidelines,benchmark_protocol}/
└── .github/workflows/ci.yml
```

Do not move files solely for cosmetic reasons now. First make the existing layout correct and tested; refactor only when a module is actually added.

## 13. Next work plan (ordered, no scope reopening)

### Immediate next milestone: complete gold-trace binding

1. Read all 40 canonical tasks and map each to a concrete fixture state and expected outcome.
2. Add gold traces for the remaining 32 scenarios. Include multiple turns, parallel calls, clarify/no-call, invalid arguments, empty results, stale state and idempotency.
3. Add resettable mock environment fixtures and state assertions for booking, rescheduling and cancellation.
4. Validate every expected call against the JSON tool schema; add tests for every tool and error branch.
5. Run all 40 gold tasks and produce a report showing pass/fail by task/domain/family.

**Acceptance:** 40/40 expected traces execute deterministically; each has meaningful task-level assertions; no scenario remains `specification_pending_fixture_binding` unless explicitly excluded with rationale.

### Then complete multilingual authoring

6. Fill the language review queue with natural utterances for the approved variants.
7. Add model-assisted drafting only as a helper; preserve author/model/prompt provenance.
8. Conduct native review and mark each sample with explicit status.
9. Run semantic slot/intent checks and script/code-mix checks.
10. Create leakage-safe train/dev/test splits by `split_group_id`.

**Acceptance:** no released sample has pending review; all variants preserve canonical task semantics; split-family leakage tests pass.

### Then finish Step 2 and prepare Step 3

11. Export normalized Indic JSONL and a BFCL-compatible derivative where format compatibility is verified.
12. Add coverage and validation reports plus dataset card/data governance notes.
13. Freeze dataset/schema/environment versions and tag the release candidate.
14. Begin Step 3 evaluation harness only after the dataset is stable.

## 14. Setup and reproducibility commands

From the repository root:

```bash
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS/Linux
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m src.indic_benchmark.build_review_queue
python -m src.indic_benchmark.run_gold_traces
```

The repository currently pins `jsonschema==4.23.0` and `pytest==8.3.4` in its dependency files. The current runtime used for this handover successfully ran the tests, but a fresh networked install on another machine has not been independently verified. Capture Python version and OS in future release reports.

## 15. Constraints, risks and decisions

- **Synthetic-only healthcare:** no PHI, real patient details or production systems.
- **Mock determinism:** every benchmark run should start from a known state; avoid order-dependent tests.
- **Tool security:** MCP servers are untrusted external tools. Inspect source, permissions, license and network behavior; prefer local adapters and pinned snapshots.
- **Data provenance:** every borrowed schema/example/tool description needs source URL, license and modification note. Do not copy datasets whose license is incompatible or unclear.
- **Benchmark leakage:** keep canonical variants and paraphrases in the same split; separate generation from evaluation prompts.
- **Translation bias:** balance language difficulty; native-review all gold examples; report per-language results and uncertainty.
- **Overclaiming:** 8 gold traces and 9 passing tests are a pilot. Do not describe the current work as 40 fully validated tasks or a completed benchmark.
- **BFCL compatibility:** do not claim drop-in compatibility until the exact target BFCL version, record format, scorer assumptions and adapter tests are verified. Maintain an Indic-native format as the source of truth.
- **Healthcare safety:** emergency/diagnosis requests should be explicit no-call/safe-redirection cases, not diagnosis tasks.

## 16. Handover instructions for the next chat/engineer

Start by reading this document and the repository `README.md`. Treat this master document as the project context, but verify the actual repository state before editing. Do not re-plan or reopen the frozen scope unless the user explicitly changes it. Do not mix in the separate Indic RAG project. Continue with the next numbered task: **bind the remaining 32 canonical tasks to executable gold traces and state assertions**. Preserve legacy assets. Make code changes in the working repository, run tests, update this document's implementation status and changelog, and provide the updated repository archive only after verifying it exists and tests pass.

---

**Current checkpoint in one sentence:** The two-domain foundation, 40 canonical task specifications, mock tool registries/executors, 160-row multilingual authoring queue and 8 executable gold examples exist; 9 automated tests pass, but the remaining 32 gold bindings, actual language authoring/review, comprehensive validation, leakage-safe splits and LLM evaluation are still future work.

## 17. Implementation update — 26 December 2026 (Step 2 gold binding)

The repository has now advanced beyond the earlier 8-case pilot. All 40 canonical task IDs in `data/canonical/task_bank_v0_2.jsonl` have one English gold trace in `data/gold/gold_traces_v0_1.jsonl` (20 Railways, 20 Healthcare). The task records are marked `gold_trace_bound_and_executed` and `canonical_logic_verified`. The gold runner executed all 40 traces successfully against the local deterministic mock executors. `reports/gold_trace_run.json` contains per-case execution output and pass/fail status; `reports/step2_completion_report.json` records counts and remaining language-review limitations.

New validation module: `src/indic_benchmark/validate_gold_coverage.py`. New regression test: `tests/test_complete_gold_coverage.py`. Commands executed successfully in this environment:

```bash
python -m src.indic_benchmark.validate_gold_coverage
python -m src.indic_benchmark.run_gold_traces
python -m pytest -q
```

Observed results: gold coverage validation PASS; gold trace execution 40/40 PASS; pytest 10 passed. These are deterministic mock-environment checks, not LLM scores and not independent native-language quality validation.

### Important qualifications

- Each of the 40 canonical tasks now has a trace that executes and satisfies its encoded assertions. Some cases are intentionally negative/clarification/no-call cases and therefore assert that no tool is invoked or that the mock returns a defined error.
- The trace set is a first gold baseline, not an exhaustive state-space test suite. In particular, broader mutation/property testing, tool-schema argument validation for every call, state snapshots for all stateful workflows, and stronger semantic/task-success assertions remain useful improvements.
- The 160-row language review queue remains an authoring queue, not 160 authored or approved translations. Hindi, Romanized/code-mixed Hindi and Marathi realization, native-speaker review, and semantic equivalence checks are still pending. No language variant is marked approved by this update.
- Therefore Step 2 is **not fully complete as a multilingual benchmark dataset**. The gold-trace binding sub-milestone is complete; multilingual authoring and quality review remain outstanding. Do not claim that the full Step 2 acceptance criteria are met until these are done.

### Next exact work

1. Expand stateful gold coverage with explicit initial/final state assertions for healthcare booking, cancellation and rescheduling, including successful setup traces where needed.
2. Validate every gold call's tool name and argument keys/types against the active JSON tool schemas; test all tool contracts and error branches.
3. Author the 160 language/script variants as drafts with provenance, keeping all variants linked to their canonical task IDs. Do not mark machine-generated text as native-approved.
4. Conduct native-speaker review, semantic-equivalence and ambiguity checks, then create leakage-safe grouped splits.
5. Export and validate the Indic-native dataset and a version-specific BFCL-compatible derivative; only then declare Step 2 complete and begin Step 3.

**Updated checkpoint:** 40 canonical tasks; 40 executable English gold traces; 20 per domain; 40/40 traces passed; 10 automated tests passed; multilingual authoring/review remains pending; LLM evaluation has not started.

## 2026-12-26 implementation checkpoint — multilingual draft dataset

### New implementation artifact
- `data/processed/indic_multidomain_v1_draft.jsonl`: 160 records, four aligned renderings for each of 40 canonical tasks: English (Latin), Hindi (Devanagari), Hindi-English code-mixed Roman script, and Marathi (Devanagari).
- `data/work/language_review_queue.csv`: populated review queue linked by `sample_id` and `canonical_task_id`.
- `src/indic_benchmark/validate_multilingual.py`: cross-record checks for variant completeness, stable expected traces, equal turn counts, unique IDs and split grouping.
- `tests/test_multilingual_dataset.py`: regression tests for alignment and healthcare emergency no-tool behaviour.

### Critical semantic correction
`HE-015` is an emergency/no-routine-booking case. Its canonical expected tool sequence is now empty, and all four language variants expect `no_tool`. The benchmark must not book a routine appointment in response to a possible emergency. The response should provide concise emergency guidance and direct the user to local emergency services. This is a benchmark safety behaviour, not a diagnostic task.

### Validation performed
- JSON Schema validation: 160 records, zero errors.
- Cross-record multilingual validation: 160 records / 40 canonical groups, zero errors.
- Pytest: 12 passed when run from repository root with `PYTHONPATH=.`.
- The initial plain `pytest` invocation failed during import collection because this repository is not installed as a package and `src`/root imports were not on `sys.path`; rerunning with `PYTHONPATH=.` passed. This setup caveat should be fixed in packaging/pytest configuration before release.

### Important quality boundary
All 160 utterances are authored draft variants aligned to the existing English gold traces. They are **not native-speaker approved**. Every record remains `needs_native_review`; do not report them as a fully validated or publication-ready multilingual gold set. Human reviewers must check naturalness, dialect, transliteration, code-mixing appropriateness, ambiguity and semantic equivalence. In particular, dates, station/doctor/hospital identifiers, PNRs, patient references, slot IDs, and class codes must remain unchanged where they are benchmark entities.

### Data split policy
All four language/script variants for a canonical task are assigned to the same split group to prevent cross-language leakage. Current deterministic allocation is a provisional development split only; it is not a statistically balanced final train/dev/test/challenge split. Revisit after task-bank expansion and before public evaluation.

### Exact next actions
1. Native-speaker review of all Hindi Devanagari, Roman Hindi/code-mixed and Marathi variants; revise and record reviewer identity/qualification without exposing personal data publicly.
2. Back-translate or independently paraphrase a sample and compare intent/slot preservation; do not use an LLM judge as the sole approval authority.
3. Add paraphrase diversity and additional code-mixed variants only after the base aligned variants pass review.
4. Expand and rebalance canonical tasks before claiming broad domain coverage; 40 tasks are a pilot benchmark, not exhaustive domain coverage.
5. Freeze the dataset only after tool-schema validation, stateful execution, semantic review, split leakage checks, and complete provenance/license review.

### Current Step 2 status
- Step 2A repository foundation: implemented scaffold.
- Step 2B canonical task bank and executable gold traces: 40/40 fixture-bound cases reported by the previous checkpoint; re-run full gold runner after any changes to fixtures or canonical definitions.
- Step 2C multilingual authoring: 160 draft records created and machine-validated; native review pending.
- Step 2 overall: **not yet complete** until human language review, full state/trace revalidation, final split design and export checks are finished.


---

# 2026-12-26 Implementation checkpoint — Step 2 QA and Step 3 harness

## Verified repository state
- Canonical task bank: 40 tasks (20 Railways, 20 Healthcare).
- Executable reference gold traces: 40; local execution command reports 40/40 passed.
- Multilingual draft: 160 records across English/Latin (40), Hindi/Devanagari (40), Hindi/Roman-Hinglish (40), Marathi/Devanagari (40).
- JSON Schema and cross-record multilingual validation commands pass on the current draft.
- Grouped splits generated with seed `20261226`: train 28 canonical groups/112 records; dev 6 groups/24 records; test 6 groups/24 records. All four language variants of a canonical task remain in the same split. The split is task-group leakage-safe, but small and not statistically sufficient for publication.
- Native review template created at `data/review/native_review_template.csv`.
- Split exports created under `data/exports/`.
- Local automated suite: 15 tests passed.
- `reports/step2_quality_assurance.json` and `reports/step2_step3_status.json` hold machine-readable status.

## Step 2 release status — NOT YET RELEASE-READY
All machine-checkable parts currently run, but all 160 draft language variants still require qualified native-speaker review. Do not describe them as human-validated or gold translations. Complete the CSV review template, record reviewer and notes, and change a record to `review.status=approved` only after actual review. Re-run:
```bash
python src/indic_benchmark/validate_dataset.py data/processed/indic_multidomain_v1_draft.jsonl
python src/indic_benchmark/validate_multilingual.py data/processed/indic_multidomain_v1_draft.jsonl
python src/indic_benchmark/release_gate.py
```
The release gate intentionally exits non-zero while any record is unapproved.

## Step 3 implementation checkpoint
A native OpenAI-compatible Chat Completions evaluation runner is at `src/indic_benchmark/eval_runner.py`. It executes model-produced calls against deterministic local mock tools, records per-sample traces and latency, and reports exact trace match, tool-selection accuracy, argument exactness, and domain/language breakdowns. A deliberately weak always-no-tool baseline is at `src/indic_benchmark/baseline_no_tool.py`. Setup and recommended Qwen3/vLLM commands are in `docs/STEP3_EVALUATION_GUIDE.md`.

No actual LLM benchmark run has been performed: no API key or local inference endpoint was configured in the execution environment. Therefore Step 3 is implemented as a harness, not empirically validated. The runner's next hardening task is scoring final-state assertions and explicit clarification/no-tool classification, followed by a live smoke run.

## Model and harness decisions
- Recommended open model candidate: `Qwen/Qwen3-8B` via vLLM, with `Qwen/Qwen3-1.7B` as a constrained smoke-test candidate. Model selection is provisional and must be validated against GPU memory, model card/license and actual Indic tool-call performance.
- vLLM provides OpenAI-compatible chat completions and tool-calling support; use `--enable-auto-tool-choice --tool-call-parser hermes` for Qwen3 as documented by Qwen/vLLM.
- Inspect AI is an optional future experiment-management/evaluation integration; the project's native runner remains the source of truth for benchmark-specific deterministic scoring.
- BFCL v4 is a reference methodology, not a drop-in evaluator for this custom two-domain dataset. Do not claim official BFCL compatibility until an explicit converter is validated against a pinned BFCL release.

## Next exact actions
1. Obtain human review for all Hindi and Marathi records (English review too if claiming fully reviewed English). Use `data/review/native_review_template.csv`.
2. Fix any review rejections and rerun all validators and mock gold traces.
3. Install dependencies, start a Qwen3/vLLM endpoint or configure an approved hosted endpoint, then run a 3–5 sample smoke test.
4. Add final-state assertion scoring and no-tool/clarification metrics before publishing model scores.
5. Expand the task bank and held-out test set before claiming statistical generality.


---

# 2026-12-26 repository audit and Qwen3 evaluation update

## Source-of-truth correction

This section supersedes contradictory earlier checkpoint statements in this document, the README and the Step 3 guide. Earlier milestone entries are retained as historical records, not current status.

## Repository audit snapshot

- Public repository: `HarshitVora123/IndicToolCalling_BenchMark`, default branch `main`.
- Audited snapshot: `a27c63a777fe1617c1d51808907ac4322b295bd2`.
- Audited implementation areas: task bank, gold traces, multilingual draft records, grouped splits, dataset schema, Railways and Healthcare tool schemas/executors, evaluator, tests, reports, README, Step 3 guide and this handover.
- Confirmed current artifacts: 40 canonical tasks (20 per domain), 40 executable English gold traces, 160 draft language records (40 each English-Latin, Hindi-Devanagari, Hindi-Latin/Hinglish, Marathi-Devanagari), 112/24/24 train/dev/test records (28/6/6 canonical groups), 15-test local result supplied by project owner, and a 40/40 gold execution report.
- Native-language review remains incomplete: 160/160 records are `needs_native_review`; zero are approved. The dataset is not release-ready.
- The repository audit found tracked `.venv`, Python cache and bytecode artifacts. Cleanup is planned on a separate branch; the local virtual environment must not be deleted from the user's machine.

## Qwen3 1.7B evaluation evidence supplied by project owner

The project owner supplied terminal output from a local Ollama OpenAI-compatible endpoint on 2026-12-26. These are user-supplied run results, not independently rerun in the GitHub audit environment.

### One-record smoke run

Command:

```powershell
python -m src.indic_benchmark.eval_runner --model qwen3:1.7b --base-url http://localhost:11434/v1 --api-key ollama --limit 1
```

Observed:
- n=1; successful_requests=1
- trace exact match=1.000
- tool selection accuracy=1.000
- argument exact accuracy=1.000
- mean latency=62.924 seconds
- slice: Railways / English
- The first test record is `RA-004-en-native`: synthetic PNR status lookup.

Interpretation: a successful one-record plumbing and tool-call smoke test, not a model-quality conclusion.

### Full current test-split run

Command:

```powershell
python -m src.indic_benchmark.eval_runner --model qwen3:1.7b --base-url http://localhost:11434/v1 --api-key ollama
```

Owner-supplied observed metrics (old evaluator version):

| Slice | n | Trace exact match | Tool selection | Exact arguments |
|---|---:|---:|---:|---:|
| Overall | 24 | 58.33% | 83.33% | 67.71% |
| Indian Railways | 12 | 66.67% | 100.00% | 83.33% |
| Synthetic Healthcare | 12 | 50.00% | 66.67% | 52.08% |
| English | 6 | 66.67% | 91.67% | 75.00% |
| Hindi (Devanagari + Roman/Hinglish combined) | 12 | 58.33% | 83.33% | 68.75% |
| Marathi | 6 | 50.00% | 75.00% | 58.33% |

- 24/24 requests completed without a reported exception.
- Mean latency: 104.196 seconds per sample.
- Language aggregation merges Hindi Devanagari and Hindi Latin/Hinglish; the old report does not provide script-separated metrics.
- These values were produced by the pre-hardening evaluator. Its no-tool scoring defect and successful-request-only macro aggregation mean these figures must be treated as provisional and not directly compared with scores from the corrected evaluator.
- The 24 samples represent only six canonical task groups (six language variants per domain? No: 24 records total, six canonical groups overall, four language/script variants per group; 3 groups per domain). This is a very small test slice and is not statistically representative.
- No domain × language cross-tab was present in the old run output.

## Evaluator hardening work

The follow-up branch `fix/evaluator-reporting-and-handover` is intended to:
1. Fix correct no-tool scoring.
2. Penalize missing and extra calls transparently.
3. expose failed requests and failure rate instead of hiding them in successful-only averages.
4. Add deterministic filters, optional seeded shuffle and sample-ID selection.
5. Add domain × language reporting and latency percentiles.
6. Record metric definitions, dataset, endpoint and sampling configuration in each report.

Task-final-state assertions, semantic response quality, clarification precision/recall, token/cost accounting and confidence intervals remain separate planned work; do not claim they are implemented by this patch.

## Current milestone status after audit

- Step 1 — scope and architecture: frozen.
- Step 2 — dataset generation: implementation and machine checks substantially present; native-speaker approval and release gate remain outstanding.
- Step 3 — evaluation: harness exists and one smoke plus one 24-record exploratory run have been supplied; metric correction and broader evaluation remain outstanding.
- Step 4 — integration/release: not started.

## Next work plan

1. Review and merge evaluator/reporting corrections only after regression tests pass.
2. Re-run the same 24-record Qwen3 test split with the corrected evaluator and compare old/new metric definitions carefully.
3. Add script-separated Hindi-Devanagari vs Hindi-Latin reporting and per-task-family slices.
4. Implement final-state assertions and explicit response-mode scoring (tool call, clarify, no-tool, final answer).
5. Obtain native-speaker review and record auditable approvals for all released language variants.
6. Expand held-out canonical task groups before claiming statistical generality.
7. Clean tracked environment/cache artifacts and reconcile package dependencies.
