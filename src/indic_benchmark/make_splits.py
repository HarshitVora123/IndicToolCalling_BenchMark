"""Deterministic group split: all language variants of a canonical task stay together."""
import json, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
src=ROOT/"data/processed/indic_multidomain_v1_draft.jsonl"
rows=[json.loads(x) for x in src.read_text(encoding="utf-8").splitlines() if x.strip()]
groups={}
for r in rows: groups.setdefault(r["canonical_task_id"],[]).append(r)
rng=random.Random(20261226)
by_domain={}
for domain in ("indian_railways","healthcare"):
    ids=[k for k,v in groups.items() if v[0]["domain"]==domain]
    rng.shuffle(ids)
    # 14 train, 3 dev, 3 test per domain (40 canonical groups total)
    by_domain[domain]={"train":ids[:14],"dev":ids[14:17],"test":ids[17:20]}
for split in ("train","dev","test"):
    selected=[]
    for task_id, variants in groups.items():
        domain=variants[0]["domain"]
        if task_id in by_domain[domain][split]:
            for r in variants:
                r=dict(r); r["split"]=split
                selected.append(r)
    out=ROOT/f"data/splits/{split}.jsonl"; out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in selected),encoding="utf-8")
manifest={"seed":20261226,"grouping_key":"canonical_task_id","counts":{},
          "warning":"Variants from one canonical task never cross splits; human review remains required."}
for split in ("train","dev","test"):
    rs=[json.loads(x) for x in (ROOT/f"data/splits/{split}.jsonl").read_text(encoding="utf-8").splitlines()]
    manifest["counts"][split]={"records":len(rs),"canonical_tasks":len(set(r["canonical_task_id"] for r in rs))}
(ROOT/"data/splits/split_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
print(json.dumps(manifest,indent=2))
