"""Sensitivity analysis for 'Do matching answers hide errors?', 10 December 2026.
Download the paper's paired-wording-reproduction.zip and extract it. From its root:
    python nearest.py
    node paired_review/run.mjs nearest-a.jsonl nearest-b.jsonl inspect_adapter/src/drug_approval_qa_inspect/data/cases-2025.jsonl
Tested with scikit-learn 1.8.0. Expected: 321 total, 91 flagged, 91 faulty, 0 missed.
Development examples are ranked by token-set Jaccard similarity, ties by file order.
Only the intent selector changes. Table data, lookup, grading, and both wording sets
are shared with the original experiment. This AI-assisted retrospective comparison
uses project-authored templates. It is not an independent replication.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "inspect_adapter/experiment")
from intent_lookup import DEV_INTENTS, answer, load_jsonl, mask_slots

def tokens(masked):
    return set(re.findall(r"[a-z0-9]+", masked.lower()))

class NearestTemplate:
    def __init__(self, examples):
        self.templates = [(tokens(mask_slots(row["prompt"])),
                           DEV_INTENTS[row["id"].split("-")[1]]) for row in examples]

    def predict(self, masked_prompts):
        labels = []
        for prompt in masked_prompts:
            query = tokens(prompt)
            def similarity(item):
                words, _ = item
                return len(words & query) / len(words | query)
            labels.append(max(self.templates, key=similarity)[1])
        return labels

model = NearestTemplate(load_jsonl(Path("dist/questions-2024.jsonl")))
records = json.loads(Path("dist/records.json").read_text())
for tag, source in [("a", "inspect_adapter/src/drug_approval_qa_inspect/data/reworded-2025.jsonl"),
                    ("b", "paired_review/questions-b.jsonl")]:
    with open(f"nearest-{tag}.jsonl", "w", encoding="utf-8") as out:
        for row in load_jsonl(Path(source)):
            print(json.dumps({"id": row["id"], **answer(row["prompt"], model, records)}), file=out)
