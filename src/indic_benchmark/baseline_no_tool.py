"""Floor baseline: never emits a tool call. Useful for irrelevance/no-tool calibration only."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
rows=[json.loads(x) for x in (ROOT/"data/splits/test.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
eligible=sum(1 for r in rows if r.get("expected_trace"))
no_tool=sum(1 for r in rows if not r.get("expected_trace"))
report={"baseline":"always_no_tool","test_records":len(rows),"expected_tool_call_records":eligible,
        "expected_no_tool_records":no_tool,"trace_exact_match":no_tool/max(len(rows),1),
        "note":"This deliberately weak floor baseline; it is not a competitive model."}
(ROOT/"reports/baseline_no_tool.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps(report,indent=2))
