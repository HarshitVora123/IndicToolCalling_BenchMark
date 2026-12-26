import json
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT = Path(__file__).resolve().parents[1]
def test_dataset_schema_is_valid():
    schema=json.loads((ROOT/"schemas/dataset_record.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
def test_tool_registries_have_unique_names():
    for path in [ROOT/"schemas/railways_tools.openai.json", ROOT/"schemas/healthcare_tools.openai.json"]:
        tools=json.loads(path.read_text())
        names=[t["function"]["name"] for t in tools]
        assert len(names)==len(set(names))
        assert all(t["function"]["parameters"].get("additionalProperties") is False for t in tools)
def test_legacy_dataset_is_preserved():
    p=ROOT/"data/raw/railways_v0_1.jsonl"
    rows=[json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    assert len(rows)==36
