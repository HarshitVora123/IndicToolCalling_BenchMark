"""Validate normalized benchmark JSONL records against the shared JSON Schema."""
import argparse, json
from pathlib import Path
from jsonschema import Draft202012Validator

def validate(path: Path, schema_path: Path):
    schema=json.loads(schema_path.read_text(encoding="utf-8")); Draft202012Validator.check_schema(schema)
    validator=Draft202012Validator(schema); errors=[]; count=0
    for line_no,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        count += 1
        try: record=json.loads(line)
        except json.JSONDecodeError as e: errors.append(f"line {line_no}: invalid JSON: {e}"); continue
        for err in validator.iter_errors(record):
            loc=".".join(str(x) for x in err.absolute_path) or "<root>"
            errors.append(f"line {line_no} {loc}: {err.message}")
    return count,errors

def main():
    p=argparse.ArgumentParser(); p.add_argument("dataset"); p.add_argument("--schema",default="schemas/dataset_record.schema.json"); a=p.parse_args()
    n,errors=validate(Path(a.dataset),Path(a.schema)); print(f"Records checked: {n}; errors: {len(errors)}")
    for e in errors: print(e)
    raise SystemExit(1 if errors else 0)
if __name__ == "__main__": main()
