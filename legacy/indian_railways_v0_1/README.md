# Indic Indian Railways Tool-Calling Benchmark (Starter v0.1)

## What's included
- 6 OpenAI-compatible function tool schemas.
- 12 underlying tasks represented in English, Hindi and Marathi (36 records).
- Single-turn and multi-turn cases.
- Expected tool calls, canonical arguments and expected outputs.
- Synthetic mock railway fixtures.
- A UserSim adapter template (not a claim that the canonical dataset is directly ingestible without mapping).

## Tools
1. `search_trains`
2. `check_availability`
3. `get_train_fare`
4. `get_pnr_status`
5. `get_station_details`
6. `get_train_schedule`

## Dataset fields
Each JSONL line is one language-specific sample:
- `sample_id`: unique sample identifier
- `task_id`: same underlying task across language variants
- `language`, `script`
- `interaction_type`: single_turn or multi_turn
- `user_queries`: one or more user turns
- `expected_tool_calls`: gold tool name and arguments, with turn index for multi-turn cases
- `expected_result`: expected mock result
- `validation_status`: native-speaker review is still required

## Important limitations
- All train, PNR, fare, schedule and availability data are synthetic fixtures. Do not present them as current railway information.
- Hindi and Marathi wording is an initial draft and should be reviewed by fluent/native speakers.
- Some scenarios intentionally test clarification and context carry-over. For RAIL-011, the first turn lacks the class; the assistant should ask a clarification question and only call the tool after the second turn.
- RAIL-009 tests a valid search request even though the mock fixture has no matching BSL-CSMT train result.
- This is a small starter benchmark, not a statistically representative benchmark.

## Suggested local workflow
1. Load `schemas/indian_railways_tools_openai.json` as the tool definitions for your model API.
2. Load the mock data from `mock_db/railway_mock_data.json`.
3. Implement Python functions with the exact tool names and argument keys.
4. Execute model-produced tool calls against those functions.
5. Compare predicted tool names/arguments with `expected_tool_calls`.
6. Compare tool results/task completion with `expected_result`.
7. Build a UserSim-specific adapter after checking the exact UserSim version and input contract installed in your environment.

## First evaluation metrics
- Tool selection accuracy
- Argument exact-match accuracy
- Per-argument accuracy (station, date, train number, class, PNR)
- Multi-turn call-sequence accuracy
- Clarification accuracy (for missing required information)
- End-task success
- Language-wise breakdown (English/Hindi/Marathi)
