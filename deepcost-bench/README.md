# DeepCost Bench

[简体中文](README.zh.md) · [Dataset](#dataset-v10) · [Evaluation](#evaluation) · [Results](#evaluation-results) · [Quick start](#quick-start) · [Parquet](data/test.parquet) · [JSONL](data/test.jsonl)

DeepCost Bench evaluates AI agents’ proposals to reduce engineering costs while preserving required product functions and performance. It is the first benchmark in PatSnap’s [EngineeringAgentBench (EAB)](https://huggingface.co/collections/PatSnap/engineeringagentbench-6b28e28c4ef2c41aa1ebd227).

**Version 1.0 covers 204 cost reduction tasks for household appliances.** Each task gives the agent a design brief and an Excel bill of materials (BOM). The brief specifies the baseline cost, savings target and permitted changes. The BOM lists part specifications, quantities and prices.

To build the golden test set, engineering experts rated candidate proposals on **Proposal Validity**, **Cost Reduction Strategy** and **Engineering Constraints**. These ratings served as the reference for validating the automated evaluation.

A large language model (LLM) applied each task’s rubrics to the same proposals. PatSnap then compared the LLM’s ratings with the experts’ ratings. The comparison covered **an average of 40 proposals per task**. Agreement between the LLM and the experts **exceeded 90%**.

**The score measures proposal quality.** Establishing actual savings and performance requires supplier quotes, prototype tests and production validation.

## Dataset (v1.0)

PatSnap’s in-house experts supplied the cost reduction requests and corresponding BOMs. More than 40 experts contributed to the annotations. They assessed whether each proposal specified an actionable technical change, how much potential the strategy offered in that application and whether the change could compromise required functions or performance.

The 204 tasks contain **2,884 rubrics** in total. Each rubric defines one scoring criterion and its allowed rating levels.

|Language|Tasks|Proposal Validity|Cost Reduction Strategy|Engineering Constraints|Total rubrics|
|---|---:|---:|---:|---:|---:|
|Chinese|150|300|150|1,713|2,163|
|English|54|108|54|559|721|
|Total|204|408|204|2,272|2,884|

**Distribution of tasks by number of rubrics per task**

Each task has 13 to 18 rubrics. For example, 91 tasks have 13 rubrics each.

|Rubrics per task|13|14|15|16|17|18|
|---|---:|---:|---:|---:|---:|---:|
|Tasks|91|38|56|4|5|10|

A full run has 1,020 proposal slots. If every slot contains a well-formed proposal, reviewers assign 14,420 rubric ratings, including ratings for proposals that fail a validity check.

### Files and schema

`data/test.parquet` and `data/test.jsonl` contain the same records, one task per row. Choose one format. The `asset/` directory holds 204 BOMs in Excel format. Task identifiers are stable and nonconsecutive.

|Field|Type|Meaning|
|---|---|---|
|`case_id`|string|Task identifier such as `DC-0061`|
|`language`|string|Task language, zh or en|
|`product`|string|Product name in the task language (Chinese or English)|
|`component`|string|Name of the target component for cost reduction|
|`query`|string|Original cost-reduction request|
|`task_instruction`|string|Full prompt including the request, output contract and runtime paths|
|`bom_file`|string|BOM file path relative to the repository root|
|`bom_text`|string|Text representation for review and retrieval|
|`solution_count`|int|Always 5|
|`rubrics`|list of objects|Ordered list of task-specific rubrics|

Each rubric contains `id`, `code`, `name`, `description` and `levels`. Submit ratings by `id` (e.g., `rubric-001`). The `code` (e.g., `R01`) is for display. Each level contains a numeric `score` and a `description`. The same engineering constraint rubric ID can refer to different requirements across tasks.

## Evaluation

A human reviewer or an independent LLM evaluates each proposal against the task’s design brief, BOM and rubrics. The reviewer checks whether the change is explicit and actionable, then assesses its cost reduction potential and the risks to required functions.

### Rubrics and rating levels

|Code|Dimension|Allowed scores|
|---|---|---|
|`R01`|Proposal Validity (explicit technical change)|0, 1|
|`R02`|Proposal Validity (actionability)|0, 1|
|`R03`|Cost Reduction Strategy|0, 0.5, 0.8, 1|
|`R04` onward|Engineering Constraints (10–15 product-specific requirements)|0, 0.5, 1|

### Scoring

**Proposal score.** Missing or malformed proposals score zero. A proposal also scores zero if either `R01` or `R02` is zero. Otherwise, average the 10–15 engineering constraint ratings for that proposal and apply the following formula.

```text
proposal score = 50 × strategy rating + 50 × mean constraint rating
```

A valid proposal with a strategy rating of 0.8 and a mean constraint rating of 0.9 earns 85 points. A strategy rating of 0.8 reflects an expert-defined assessment of cost reduction potential. It does not imply an 80% reduction in cost.

Average the task scores with equal weight. A full run on v1.0 includes all 204 tasks. Proposal scores, task scores and mean task scores range from 0 to 100.

## Evaluation results

The evaluation compared 18 model and agent framework combinations on the same 204 tasks.

Ranks use unrounded mean task scores. Validity is the share of each combination’s 1,020 proposals that passed both checks. The strategy and engineering constraint columns show averages across all proposals on a 100-point scale, including proposals that failed the checks. Average turns count agent turns in the final execution of each task. Execution time and token usage are per-task averages for the final run, excluding retries and grading. Time excludes queueing and environment setup. Token counts include input and output, with cached input counted once.

| Rank | Model | Agent framework | Mean score | Valid proposals | Cost reduction strategy | Engineering constraints | Avg. turns | Avg. time (s) | Avg. tokens |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | GLM-5.4 | Hermes | 69.27 | 91.76% (936/1,020) | 76.74 | 73.42 | 7.75 | 484.62 | 253,605 |
| 2 | GLM-5.4 | Claude Code | 69.11 | 94.02% (959/1,020) | 76.22 | 70.77 | 13.62 | 296.08 | 594,321 |
| 3 | GLM-5.4 | Codex | 64.87 | 88.92% (907/1,020) | 75.58 | 70.20 | 9.09 | 280.66 | 418,114 |
| 4 | Claude Sonnet 5.5 | Claude Code | 64.31 | 87.55% (893/1,020) | 76.06 | 71.15 | 7.09 | 296.33 | 475,191 |
| 5 | Claude Sonnet 5.5 | Hermes | 64.19 | 87.35% (891/1,020) | 75.30 | 71.91 | 7.37 | 412.48 | 401,885 |
| 6 | DeepSeek V4 Pro | Claude Code | 62.95 | 85.78% (875/1,020) | 75.74 | 71.21 | 11.78 | 383.17 | 480,210 |
| 7 | DeepSeek V4 Pro | Hermes | 62.05 | 83.73% (854/1,020) | 76.04 | 72.24 | 5.93 | 503.11 | 233,861 |
| 8 | Qwen4 Max | Hermes | 61.98 | 83.04% (847/1,020) | 77.85 | 72.06 | 10.05 | 524.61 | 308,291 |
| 9 | Qwen4 Max | Claude Code | 61.84 | 82.75% (844/1,020) | 77.05 | 72.61 | 9.42 | 351.10 | 388,131 |
| 10 | Claude Sonnet 5.5 | Codex | 58.75 | 80.10% (817/1,020) | 74.24 | 71.99 | 7.10 | 233.96 | 300,576 |
| 11 | DeepSeek V4 Pro | Codex | 58.08 | 80.10% (817/1,020) | 73.94 | 70.91 | 12.43 | 330.28 | 343,890 |
| 12 | Qwen4 Max | Codex | 50.79 | 68.53% (699/1,020) | 75.31 | 72.00 | 12.75 | 330.67 | 434,862 |
| 13 | Kimi K3.1 Pro | Hermes | 47.44 | 64.41% (657/1,020) | 73.54 | 74.86 | 11.90 | 641.14 | 488,934 |
| 14 | Kimi K3.1 Pro | Claude Code | 41.57 | 56.57% (577/1,020) | 73.34 | 75.75 | 16.56 | 625.18 | 805,064 |
| 15 | Kimi K3.1 Pro | Codex | 40.26 | 55.29% (564/1,020) | 71.93 | 74.64 | 13.58 | 486.06 | 395,469 |
| 16 | GPT-6.2 Sol | Hermes | 30.90 | 40.69% (415/1,020) | 72.24 | 81.00 | 9.80 | 340.02 | 414,566 |
| 17 | GPT-6.2 Sol | Claude Code | 28.97 | 37.84% (386/1,020) | 72.21 | 81.69 | 21.98 | 206.93 | 708,275 |
| 18 | GPT-6.2 Sol | Codex | 27.00 | 35.10% (358/1,020) | 71.83 | 80.76 | 15.40 | 213.67 | 508,257 |

## Quick start

Choose one of the three options below. Each example loads `DC-0061` into `task` and identifies its BOM file. The evaluation commands also require the repository’s scripts and examples. Use the same repository revision for the task data, BOMs and scorer.

### Load a task and its BOM from Hugging Face

```bash
python3 -m pip install datasets huggingface_hub
```

Loading the dataset gives you `bom_text` and the relative BOM file path `bom_file`. Download the original BOM in Excel format separately. Change `case_id` to select a different task.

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

### Read one task from local JSONL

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

### Load a local Parquet file

Install `datasets` with `python3 -m pip install datasets`. Run the example from the repository root.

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

## Prompts

| Purpose | English | 中文 |
|---|---|---|
| Generate proposals | [English template](prompts/generation.en.md) | [Chinese template](prompts/generation.zh.md) |
| Score one proposal | [English translation](prompts/judge.en.md) | [Chinese template](prompts/judge.zh.md) |

**Generation**　Replace `{{query}}` with the case’s `query` and provide the Excel workbook. Alternatively, use `task_instruction` directly without appending the request again.

**Scoring**　The original evaluation used Chinese judge messages for both languages. The template identifies the Cost Reduction Strategy criterion by its `name`. Return its `id` in the ratings. Fill `{{项目输入}}`, `{{BOM}}` and `{{当版 Rubric}}` with `query`, `bom_text` and the full case-specific `rubrics` JSON, respectively. The English translation uses `{{query}}`, `{{bom_text}}` and `{{rubrics}}`.

Evaluate one proposal at a time. Render its six fields in order as Markdown, split the text into sentences and number the passages consecutively from `[1]`. Keep a mapping to the original text. Insert the result into `{{方案}}` or `{{proposal}}` in the translation. Verify the evidence, convert the returned `items` into an object mapping each `id` to its `score`, and preserve proposal order in [ratings.json](examples/ratings.json).

## Running the agent

### Prepare the inputs

Give the agent only `task["task_instruction"]` and the BOM in Excel format. The instruction already includes `query`. Mount the file at `/app/data/bom.xlsx` using `bom_path` from the Hugging Face example or `task["bom_file"]` relative to the local repository root. Keep rubrics and rating examples outside the agent’s workspace.

### Submit five ranked proposals

Follow the task’s language and constraints. Rank the five proposals in order of preference. For each proposal, explain the design, costs and validation plan.

- Describe the technical change and the steps needed to implement it.
- Compare costs before and after the change. Include tooling and other expenses, calculate net savings and state whether they meet the target.
- Flag assumptions that need verification and explain how to test each affected function.

Write a UTF-8 JSON array of five objects to `/results/solutions.json`. Each object must contain exactly the six fields in the [submission template](examples/solutions.template.json).

| Fields | Required value |
|---|---|
| `title`, `summary`, `current_state`, `problem_identification`, `solution` | A nonempty string for each field |
| `implementation_steps` | A nonempty array of nonempty strings in execution order |

Save each task’s output under its `case_id` before reusing the output path. For runs outside a container, update the paths in the instruction and validation command to match the local files.

## Running the evaluation

Run the commands from the repository root.

### 1. Validate the submission format

```bash
python3 evaluation/validate.py /results/solutions.json
```

### 2. Rate each proposal

Give the designated judge model the task brief, BOM, proposals and rubrics. For each proposal, the model assigns one rating per rubric using the allowed levels. Save the ratings in `ratings.json` following the [example format](examples/ratings.json).

### 3. Aggregate ratings

```bash
python3 evaluation/score.py ratings.json --full
```

The script aggregates the model’s ratings into proposal scores. It averages the five proposal scores for each task, then averages the task scores to produce the final benchmark score.

Use `--full` to require all 204 tasks. Omit it to report results for a subset.

### Scorer output

| Field | Meaning |
|---|---|
| `mean_task_score` | Final score across all included tasks (0–100) |
| `by_language` | Mean task score for each language |
| `task_score` | Score for one task (0–100) |
| `overall` | The same task score on a 0–1 scale, calculated as `task_score / 100`.  |
| `function` | Mean engineering constraint rating across five proposals |
| `cost_reduction` | Mean strategy rating across five proposals |

Both `function` and `cost_reduction` retain ratings for well-formed proposals that fail a validity check. 
### Optional example

Check the submission template and test score aggregation with synthetic ratings. Neither command runs the judge model.

```bash
python3 evaluation/validate.py examples/solutions.template.json
python3 evaluation/score.py examples/ratings.json
```

## License

### Data and documentation

The DeepCost Bench data files, task instructions, rubrics, BOM files, examples and both READMEs are licensed under [Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](LICENSE). You may share and adapt these materials for noncommercial purposes. When sharing, give appropriate credit, include a [link to the license](https://creativecommons.org/licenses/by-nc/4.0/) and indicate any changes. Commercial use requires separate permission.

### Evaluation scripts

[evaluation/score.py](evaluation/score.py) and [evaluation/validate.py](evaluation/validate.py) are licensed under the [MIT License](evaluation/LICENSE), which permits commercial use. Retain the copyright and permission notices in all copies or substantial portions of the software. The MIT License applies only to these two scripts.
