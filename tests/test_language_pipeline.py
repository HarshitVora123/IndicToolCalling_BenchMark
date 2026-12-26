import csv, json
from pathlib import Path
from src.indic_benchmark.build_review_queue import build_queue

ROOT=Path(__file__).resolve().parents[1]
def test_review_queue_has_four_language_script_variants_per_task(tmp_path):
    out=tmp_path/"queue.csv"
    n,m=build_queue(ROOT/"data/canonical/task_bank_v0_2.jsonl",out)
    assert n==40 and m==160
    rows=list(csv.DictReader(out.open(encoding="utf-8-sig")))
    assert len(rows)==160
    assert {r["language"] for r in rows}=={"en","hi","mr"}
    assert any(r["language"]=="hi" and r["script"]=="Latin" for r in rows)
    assert all(not r["utterance"] for r in rows)  # no invented translations
