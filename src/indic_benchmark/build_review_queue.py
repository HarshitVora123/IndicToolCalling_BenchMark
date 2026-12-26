"""Create a translation/authoring queue; never fabricate translations."""
import argparse, csv, json
from pathlib import Path

LANGUAGES = [("en", "Latin", "English"), ("hi", "Devanagari", "Hindi"), ("hi", "Latin", "Romanized Hindi / Hindi-English code-mix"), ("mr", "Devanagari", "Marathi")]
FIELDS = ["canonical_task_id", "domain", "canonical_intent", "required_slots", "expected_tool_sequence", "task_family", "edge_case_tags", "language", "script", "variant_style", "utterance", "review_status", "review_notes"]

def build_queue(task_path: Path, output_path: Path):
    tasks = [json.loads(line) for line in task_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for task in tasks:
            for lang, script, style in LANGUAGES:
                writer.writerow({"canonical_task_id": task["task_id"], "domain": task["domain"],
                    "canonical_intent": task["canonical_intent"], "required_slots": json.dumps(task["required_slots"], ensure_ascii=False),
                    "expected_tool_sequence": json.dumps(task["expected_tool_sequence"], ensure_ascii=False),
                    "task_family": task["task_family"], "edge_case_tags": json.dumps(task["edge_case_tags"], ensure_ascii=False),
                    "language": lang, "script": script, "variant_style": style, "utterance": "",
                    "review_status": "needs_translation_or_native_authoring", "review_notes": ""})
    return len(tasks), len(tasks) * len(LANGUAGES)

def main():
    p=argparse.ArgumentParser(); p.add_argument("--tasks", default="data/canonical/task_bank_v0_2.jsonl"); p.add_argument("--out", default="data/work/language_review_queue.csv"); a=p.parse_args()
    n,m=build_queue(Path(a.tasks),Path(a.out)); print(f"Loaded {n} canonical tasks; created {m} language/script review rows at {a.out}")
if __name__ == "__main__": main()
