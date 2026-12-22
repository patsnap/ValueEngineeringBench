---
license: cc-by-nc-4.0
pretty_name: PatSnap DeepCost Bench
language:
- zh
- en
tags:
- benchmark
- engineering
- cost-reduction
- bill-of-materials
- agents
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: test
    path: data/test.parquet
---

# DeepCost Bench: Evaluating AI Agents for Household Appliance Cost Reduction under Functional Constraints

English · [简体中文](README.zh.md) · [Parquet](data/test.parquet) · [JSONL](data/test.jsonl) · [Scorer](evaluation/score.py)

DeepCost Bench, part of **[EngineeringAgentBench (EAB)](https://huggingface.co/collections/PatSnap/engineeringagentbench-6b28e28c4ef2c41aa1ebd227)**, asks a practical question. **Given a bill of materials (BOM) and a component cost target, can an AI agent propose five actionable changes and explain how each would affect product functions?**

Each of the 204 tasks pairs an expert-supplied request and Excel workbook with criteria for reviewing individual proposals. The benchmark scores the proposed engineering change, its feasibility as described, the cost-reduction method and the treatment of product functions. Actual savings and production performance require separate verification.

## Data Sources

PatSnap’s in-house experts provided the cost-reduction requests (queries) and bills of materials (BOMs) for all 204 tasks.

## Task instructions

In `DC-0061`, the goal is to reduce the cost of the outdoor air intake duct in a home ventilation unit by at least 10%. Annual production is 30,000 units, and the reference price is CNY 13.96 per duct. Only the duct’s material, structure or manufacturing process may change. Each proposal must explain how it preserves airflow, sealing, weather resistance and installation compatibility, and assess the effects on pressure drop and condensation risk.

1. Use `task_instruction` as the prompt. It already includes `query`. Mount the workbook referenced by `bom_file` at `/app/data/bom.xlsx`. Give the agent only the instruction and input materials. Keep `rubrics` and rating examples separate.
2. Rank five proposals in order of recommendation. Explain the change, costs before and after it, tooling and related expenses, net savings, target attainment and validation steps. Flag unsupported assumptions as pending verification. Follow the individual task's language and constraints.
3. Write a UTF-8 JSON array to `/results/solutions.json`. Each proposal must contain exactly six fields. Use nonempty strings for `title`, `summary`, `current_state`, `problem_identification` and `solution`. Use a nonempty ordered array of nonempty strings for `implementation_steps`.

The [submission template](examples/solutions.template.json) illustrates the required shape only. Adapt paths for non-container runs. Report text-only runs separately because `bom_text` does not fully preserve spreadsheet layout, formulas or formatting.

## Coverage

|Language|Tasks|Admission items|Method items|Functional items|Total items|
|---|---:|---:|---:|---:|---:|
|Chinese|150|300|150|1,713|2,163|
|English|54|108|54|559|721|
|Total|204|408|204|2,272|2,884|

|Items per task|13|14|15|16|17|18|
|---|---:|---:|---:|---:|---:|---:|
|Tasks|91|38|56|4|5|10|

A complete run produces 1,020 proposals and requires 14,420 individual ratings if all proposals are valid.

## Files and schema

`data/test.parquet` and `data/test.jsonl` contain the same records, one task per row. Choose one format. The `asset/` directory holds 204 Excel workbooks. Task identifiers are stable and nonconsecutive.

|Field|Type|Meaning|
|---|---|---|
|`case_id`|string|Task identifier such as `DC-0061`|
|`language`|string|Task language, zh or en|
|`product`|string|Product name in the task language (Chinese or English)|
|`component`|string|Name of the target component for cost reduction|
|`query`|string|Original cost-reduction request|
|`task_instruction`|string|Full prompt including the request, output contract and runtime paths|
|`bom_file`|string|Workbook path relative to the repository root|
|`bom_text`|string|Text representation for review and retrieval|
|`solution_count`|int|Always 5|
|`rubrics`|list of objects|Ordered grading criteria|

Each criterion contains `id`, `code`, `name`, `description` and `levels`. Submit ratings by `id` (e.g., `rubric-001`). The `code` (e.g., `R01`) is for display. Each level contains a numeric `score` and a `description`. The same functional criterion ID can refer to different functions across tasks.

## Quick start

Each Python example runs independently. Install `datasets` and `huggingface_hub` for the first three examples.

```bash
python -m pip install datasets huggingface_hub
```

### 1. Load from Hugging Face (recommended)

```python
from datasets import load_dataset

ds = load_dataset("PatSnap/deepcost-bench", split="test")
assert len(ds) == 204
task = next(row for row in ds if row["case_id"] == "DC-0061")
print(task["case_id"], task["bom_file"])
```

### 2. Load a local Parquet file

Run from the root of the downloaded or extracted repository. This example works offline.

```python
from datasets import load_dataset

ds = load_dataset(
    "parquet",
    data_files={"test": "data/test.parquet"},
    split="test"
)

assert len(ds) == 204
task = next(row for row in ds if row["case_id"] == "DC-0061")
print(task["case_id"], task["bom_file"])
```

### 3. Download the BOM workbook for a task

Loading the dataset gives you `bom_text` and the relative workbook path `bom_file`. Download the original Excel file separately. Change `case_id` to select a different task.

```python
from datasets import load_dataset
from huggingface_hub import hf_hub_download

repo_id = "PatSnap/deepcost-bench"
case_id = "DC-0061"
ds = load_dataset(repo_id, split="test")
task = next(row for row in ds if row["case_id"] == case_id)
bom_path = hf_hub_download(
    repo_id=repo_id,
    repo_type="dataset",
    filename=task["bom_file"],
)
print(bom_path)
```

### 4. Read one task from local JSONL

Run from the repository root using only the Python 3 standard library.

```python
import json
from pathlib import Path

with open("data/test.jsonl", encoding="utf-8") as f:
    task = next(row for row in map(json.loads, f) if row["case_id"] == "DC-0061")
assert task["case_id"] == "DC-0061"
assert Path(task["bom_file"]).is_file()
print(task["component"], task["bom_file"])
```

## Evaluation

Review each proposal and its implementation steps against the request and BOM. Select one allowed score per criterion. Keep the rationale, supporting quotations and validation conditions for review. Complete missing ratings before aggregation.

|Code|Dimension|Allowed scores|
|---|---|---|
|`R01`|Explicit technical change|0, 1|
|`R02`|Actionability|0, 1|
|`R03`|Cost-reduction methodology|0, 0.5, 0.8, 1|
|`R04` onward|10–15 product functions|0, 0.5, 1|

When `R01` and `R02` both equal 1, the **proposal score = 50 × methodology score + 50 × mean functional score**. If either admission criterion scores 0, the proposal earns zero.

Only the first five proposals count, in submission order. Missing or malformed proposals score zero. The denominator is always five. For example, four valid proposals worth 100 points each and one missing proposal yield a task score of 80.

|Output field|Meaning|
|---|---|
|`task_score`|Task score on a 0–100 scale|
|`overall`|Task score divided by 100, on a 0–1 scale|
|`function`|Mean functional score across five proposals, including the raw scores of valid proposals that fail admission|
|`cost_reduction`|Mean methodology score across five proposals, also including raw scores for valid proposals that fail admission. This metric does not measure realized savings.|

### Output Validation and Scoring Examples

Evaluation has three steps. First, run `validate.py` to check the submission format. Next, a human reviewer or an independent judge model scores each proposal against every criterion. Finally, `score.py` aggregates the supplied ratings. Neither script judges the engineering quality of a proposal.

Run the two independent examples below from the repository root. The first checks the submission template. The second uses synthetic ratings.

```bash
python3 evaluation/validate.py examples/solutions.template.json
python3 evaluation/score.py examples/ratings.json
```

In the [sample ratings](examples/ratings.json), each `case_id` maps to an array of rating objects in submission order. Each object maps every rubric `id` to an allowed numeric score. Use `null` only for a missing or confirmed invalid proposal. Incomplete ratings or scores outside the allowed levels trigger an error.

For a complete run, use `python3 evaluation/score.py ratings.json --full` to require all 204 tasks. `mean_task_score` weights each included task equally. `by_language` reports the mean for each language group.

## Interpretation

**Engineering scope.** A high score indicates that the proposal satisfies many of the stated criteria. Review individual functional ratings for violations of essential requirements. The field `cost_reduction` describes the method used. A value of 0.8 does not imply 80% savings. Supplier quotes, prototype tests and production validation are needed to establish actual outcomes.

**Input fidelity.** The text representation can omit formulas, layout and formatting. Report text-only agent runs separately from workbook runs. Record the evidence available to the reviewer as well as to the agent. If a cost claim depends on a formula missing from the text, consult the original workbook when available and document the relevant sheet and cells. Otherwise, flag the claim as unverified.

**Comparability.** Report task coverage, tool access, judge settings and review procedures. Interpret language summaries in light of the different product mixes. Because the criteria are public, use separate unpublished cases for blind evaluations. The examples above demonstrate file handling and score aggregation. They provide no estimate of model performance or agreement between reviewers.

## License

**Data and documentation**　The DeepCost Bench data files, task instructions, grading criteria, BOM workbooks, examples and both READMEs are licensed under [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](LICENSE). You may share and adapt these materials for noncommercial purposes. When sharing, give appropriate credit, include a [link to the license](https://creativecommons.org/licenses/by-nc/4.0/) and indicate any changes. Commercial use requires separate permission.

**Evaluation scripts**　[evaluation/score.py](evaluation/score.py) and [evaluation/validate.py](evaluation/validate.py) are licensed under the [MIT License](evaluation/LICENSE), which permits commercial use. Retain the copyright and permission notices in all copies or substantial portions of the software. The MIT License applies only to these two scripts.
