"""Dataset release gate. Never promotes unreviewed language data."""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
rows=[json.loads(x) for x in (ROOT/"data/processed/indic_multidomain_v1_draft.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
counts={}
for r in rows: counts[r["review"]["status"]]=counts.get(r["review"]["status"],0)+1
report={"records":len(rows),"review_status_counts":counts,
        "machine_checks":"available via validate_dataset.py and validate_multilingual.py",
        "release_ready":len(rows)>0 and all(r["review"]["status"]=="approved" for r in rows),
        "blocking_reason":"Native-speaker approval is required; machine checks cannot certify naturalness or semantic equivalence."}
(ROOT/"reports/release_gate.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(report,ensure_ascii=False,indent=2))
sys.exit(0 if report["release_ready"] else 2)
