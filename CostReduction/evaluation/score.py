"""Aggregate already graded CostReduction proposals. No model or network required."""
import json
import sys
from pathlib import Path

def score_task(rules, slots):
    ids = [r["id"] for r in rules]
    if len(ids) < 4 or ids != [f"rubric-{i+1:03d}" for i in range(len(ids))]:
        raise ValueError("Expected ordered public rubric IDs")
    if not isinstance(slots, list):
        raise ValueError("Expected an array of score maps")
    results = []
    for i in range(5):
        votes = slots[i] if i < len(slots) else None
        if votes is None:
            results.append(dict(admission=0, cost_reduction=0, function=0, final_score=0))
            continue
        if not isinstance(votes, dict) or set(votes) != set(ids):
            raise ValueError(f"Slot {i+1}: incomplete or unknown rubric IDs")
        for r in rules:
            value = votes[r["id"]]
            if type(value) not in (int, float) or value not in [t["score"] for t in r["levels"]]:
                raise ValueError(f"Slot {i+1}: invalid tier for {r['id']}")
        gate = int(votes[ids[0]] == votes[ids[1]] == 1)
        cost = votes[ids[2]]
        function = sum(votes[k] for k in ids[3:]) / len(ids[3:])
        results.append(dict(admission=gate, cost_reduction=cost, function=function,
                            final_score=100 * gate * (cost * .5 + function * .5)))
    passed = sum(r["admission"] for r in results)
    overall = sum(r["final_score"] for r in results) / 500
    return dict(task_score=overall*100, overall=overall, qualified_count=passed,
                admission_rate=passed/5, function=sum(r["function"] for r in results)/5,
                cost_reduction=sum(r["cost_reduction"] for r in results)/5,
                format_valid=int(len(slots)==5 and None not in slots), solutions=results)

def unique(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError(f"Duplicate JSON key: {k}")
        d[k] = v
    return d

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Aggregate one or more sets of CostReduction rubric ratings")
    parser.add_argument("ratings", type=Path, help="JSON object mapping case IDs to ordered lists of ratings")
    parser.add_argument("--full", action="store_true", help="Require every case")
    args = parser.parse_args()
    ratings = json.loads(args.ratings.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if not isinstance(ratings, dict) or not ratings:
        parser.error("Expected a non-empty object keyed by case ID")
    data = Path(__file__).resolve().parents[1] / "data/test.jsonl"
    reports = {}
    groups = {}
    with data.open(encoding="utf-8") as f:
        for line in f:
            case = json.loads(line)
            key = case["case_id"]
            if key not in ratings:
                if args.full:
                    parser.error(f"Missing {key}")
                continue
            try:
                report = score_task(case["rubrics"], ratings[key])
            except ValueError as exc:
                parser.error(f"{key}: {exc}")
            reports[key] = report
            groups.setdefault(case["language"], []).append(report["task_score"])
    if ratings.keys() - reports.keys():
        parser.error(f"Unknown cases: {sorted(ratings.keys()-reports.keys())}")
    print(json.dumps(dict(case_count=len(reports),
        mean_task_score=sum(r["task_score"] for r in reports.values())/len(reports),
        by_language={k:sum(v)/len(v) for k,v in groups.items()}, cases=reports), indent=2))

if __name__ == "__main__":
    main()
