"""Validate a solutions.json file before submitting it for review."""
import json
import sys
from pathlib import Path

FIELDS = {"title","summary","current_state","problem_identification","solution","implementation_steps"}

def text(s):
    return isinstance(s, str) and bool(s.strip())

def valid(item):
    return (isinstance(item, dict) and set(item) == FIELDS
            and all(text(item[k]) for k in FIELDS - {"implementation_steps"})
            and isinstance(item["implementation_steps"], list)
            and bool(item["implementation_steps"]) and all(map(text,item["implementation_steps"])))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 evaluation/validate.py solutions.json")
    items = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not isinstance(items, list) or len(items) != 5:
        sys.exit("Expected an array of exactly five proposals")
    bad = [i for i,v in enumerate(items,1) if not valid(v)]
    if bad:
        sys.exit(f"Invalid proposal slots: {bad}")
    print("OK: 5 proposals, each with all 6 required fields")
