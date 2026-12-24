import hashlib
import json
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "CostReduction"


def run(script, *args):
    return subprocess.check_output([sys.executable, script, *args], cwd=DATA, text=True, stderr=subprocess.PIPE)


class CostReductionTests(unittest.TestCase):
    def test_release(self):
        for line in (DATA / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split()
            self.assertEqual(hashlib.sha256((DATA / name).read_bytes()).hexdigest(), digest, name)
        with (DATA / "data/test.jsonl").open(encoding="utf-8") as f:
            rows = list(map(json.loads, f))
        self.assertEqual(len({r["case_id"] for r in rows}), 204)
        self.assertEqual(Counter(r["language"] for r in rows), {"zh": 150, "en": 54})
        self.assertEqual(sum(len(r["rubrics"]) for r in rows), 2884)
        for r in rows:
            self.assertEqual(r["solution_count"], 5)
            self.assertEqual(r["bom_file"], f'asset/{r["case_id"]}_BOM.xlsx')
            self.assertTrue((DATA / r["bom_file"]).is_file())

    def test_examples(self):
        run("evaluation/validate.py", "examples/solutions.template.json")
        report = json.loads(run("evaluation/score.py", "examples/ratings.json"))
        self.assertEqual(report["by_language"], {"zh": 39, "en": 100})
        self.assertEqual(report["mean_task_score"], 69.5)
        with self.assertRaises(subprocess.CalledProcessError):
            run("evaluation/score.py", "examples/ratings.json", "--full")

    def test_rubric_order(self):
        with (DATA / "data/test.jsonl").open(encoding="utf-8") as f:
            for row in map(json.loads, f):
                rules = row["rubrics"]
                for i, rule in enumerate(rules, 1):
                    self.assertEqual(rule["id"], f"rubric-{i:03d}")
                    levels = {level["score"] for level in rule["levels"]}
                    expected = {0, 1} if i <= 2 else {0, 0.5, 1}
                    if i == 3:
                        expected.add(0.8)
                    self.assertEqual(levels, expected, row["case_id"])
