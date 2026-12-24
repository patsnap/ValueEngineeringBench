# DeepCost Bench

[English](README.md) · [数据集](#数据集-v10) · [评测方法](#评测方法) · [评测结果](#评测结果) · [快速上手](#快速上手) · [Parquet](data/test.parquet) · [JSONL](data/test.jsonl)

DeepCost Bench 用于评估 AI 智能体提出的工程降本方案，考察方案能否在满足产品功能和性能要求的前提下降低成本。它是 PatSnap（智慧芽）推出的 [EngineeringAgentBench（EAB）](https://huggingface.co/collections/PatSnap/engineeringagentbench-6b28e28c4ef2c41aa1ebd227) 系列中的首个评测基准。

**1.0 版涵盖 204 项家用电器降本任务。** 每项任务都向智能体提供一份设计任务书和一份 Excel 格式的物料清单（BOM）。任务书列明基准成本、降本目标和允许变更的范围，BOM 列出零部件的规格、数量和价格。

为构建黄金测试集，工程专家从**方案有效性**、**降本策略**和**工程约束**三个维度对候选方案进行评分。专家评分用于检验自动评测的可靠性。

大语言模型（LLM）依据各项任务的评分细则，对同一批方案进行评分。随后，PatSnap 将模型评分与专家评分进行比对，**平均每项任务比对了 40 份方案**。模型与专家的**评分一致率超过 90%**。

**评测分数衡量的是方案质量。** 要确认实际节省的成本和产品性能，还需要获取供应商报价、开展样机测试并进行生产验证。

## 数据集 (v1.0)

PatSnap 内部专家提供了降本需求及对应的 BOM。共有 40 多位专家参与标注，评估每份方案是否明确提出了可执行的技术变更、所选策略在具体应用场景中有多大的降本潜力，以及变更是否可能影响产品必须具备的功能或性能。

204 项任务共包含 **2,884 条评分细则**。每条细则规定一项评分标准及其可选评分等级。

|语言|任务数|方案有效性|降本策略|工程约束|细则总数|
|---|---:|---:|---:|---:|---:|
|中文|150|300|150|1,713|2,163|
|英文|54|108|54|559|721|
|合计|204|408|204|2,272|2,884|

**按每项任务的评分细则数量统计的任务分布**

每项任务包含 13 至 18 条评分细则。例如，有 91 项任务各包含 13 条细则。

|每项任务的细则数|13|14|15|16|17|18|
|---|---:|---:|---:|---:|---:|---:|
|任务数|91|38|56|4|5|10|

完整评测共需提交 1,020 份方案。如果所有方案均已提交且格式正确，评审者共需逐条评分 14,420 次，未通过有效性检查的方案也计入其中。

### 文件与数据结构

`data/test.parquet` 和 `data/test.jsonl` 包含相同的记录，每行对应一项任务。任选一种格式即可。`asset/` 目录存放了 204 份 Excel 格式的 BOM。任务标识符固定不变，编号不连续。

|字段|类型|含义|
|---|---|---|
|`case_id`|string|任务标识符，例如 `DC-0061`|
|`language`|string|任务语言，`zh` 表示中文，`en` 表示英文|
|`product`|string|以任务语言（中文或英文）填写的产品名称|
|`component`|string|需要降本的目标部件名称|
|`query`|string|原始降本需求|
|`task_instruction`|string|完整提示词，包含需求、输出格式要求和运行时路径|
|`bom_file`|string|BOM 文件相对于仓库根目录的路径|
|`bom_text`|string|供查阅和检索的 BOM 文本|
|`solution_count`|int|固定为 5|
|`rubrics`|对象列表|按顺序排列的本任务评分细则|

每条细则包含 `id`、`code`、`name`、`description` 和 `levels`。提交评分时使用 `id`（例如 `rubric-001`），`code`（例如 `R01`）仅用于展示。每个评分等级包含数值型分数 `score` 和说明 `description`。在不同任务中，相同的工程约束细则 ID 可能对应不同的要求。

## 评测方法

人工评审者或独立的大语言模型依据任务书、BOM 和评分细则逐份评估方案。评审者先检查技术变更是否明确、可执行，再评估其降本潜力以及对产品所需功能的潜在影响。

### 评分细则与等级

|代码|维度|可选分值|
|---|---|---|
|`R01`|方案有效性（是否明确提出技术变更）|0、1|
|`R02`|方案有效性（是否可执行）|0、1|
|`R03`|降本策略|0、0.5、0.8、1|
|从 `R04` 起|工程约束（针对具体产品的 10 至 15 项要求）|0、0.5、1|

### 计分方法

**单份方案得分**取决于有效性检查结果及各项评分。方案缺失、格式错误，或 `R01` 和 `R02` 中任一项为 0 分时，该方案均计 0 分。其余方案先计算 10 至 15 项工程约束评分的平均值，再按下式计分。

```text
方案得分 = 50 × 降本策略评分 + 50 × 工程约束平均评分
```

例如，一份有效方案的降本策略评分为 0.8，工程约束平均评分为 0.9，则该方案得 85 分。策略评分 0.8 表示按专家制定的标准评定的降本潜力，并不意味着成本可降低 80%。

各项任务的得分按等权重取平均值。1.0 版的完整评测涵盖全部 204 项任务。方案得分、任务得分和任务平均分的范围均为 0 至 100 分。

## 评测结果

本次评测比较了 18 种模型与智能体框架组合在相同 204 项任务上的表现。

排名按未四舍五入的任务平均分确定。方案有效率为每组 1,020 份方案中同时通过两项有效性检查的比例。降本策略和工程约束均按百分制展示，取全部方案的平均值，包含未通过有效性检查的方案。平均执行轮次按每项任务最后一次执行时的智能体轮次计算。平均执行耗时和平均 Token 消耗均按每项任务最后一次执行计算，不含此前重试和评分。耗时不含排队和环境准备时间。Token 消耗为输入与输出之和，缓存输入只计一次。

| 排名 | 基础模型 | 智能体框架 | 综合得分 | 方案有效率 | 降本策略 | 工程约束 | 平均执行轮次 | 平均执行耗时（秒） | 平均 Token 消耗 |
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

## 快速上手

以下三种方式任选其一。每个示例都会将任务 `DC-0061` 加载到变量 `task` 中，并给出对应 BOM 的文件路径。运行评测命令还需要仓库中的脚本和示例。请确保任务数据、BOM 和评分脚本来自仓库的同一版本。

### 从 Hugging Face 加载任务及其 BOM

```bash
python3 -m pip install datasets huggingface_hub
```

加载数据集后，可以获取 `bom_text` 和 BOM 文件的相对路径 `bom_file`。Excel 格式的原始 BOM 需单独下载。修改 `case_id` 即可选择其他任务。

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

### 从本地 JSONL 文件读取一项任务

在仓库根目录下运行以下示例，仅需 Python 3 标准库。

```python
import json
from pathlib import Path

with open("data/test.jsonl", encoding="utf-8") as f:
    task = next(row for row in map(json.loads, f) if row["case_id"] == "DC-0061")
assert task["case_id"] == "DC-0061"
assert Path(task["bom_file"]).is_file()
print(task["component"], task["bom_file"])
```

### 加载本地 Parquet 文件

使用 `python3 -m pip install datasets` 安装 `datasets`，然后在仓库根目录下运行以下示例。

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

## 提示词

| 用途 | 中文 | English |
|---|---|---|
| 生成方案 | [中文模板](prompts/generation.zh.md) | [英文模板](prompts/generation.en.md) |
| 逐方案打分 | [中文模板](prompts/judge.zh.md) | [英文译文](prompts/judge.en.md) |

**生成方案**　将模板中的 `{{query}}` 替换为该题的 `query`，并提供 Excel 工作簿。也可直接使用 `task_instruction`，无需重复添加需求。

**打分**　中英文任务原本均使用中文评审消息。模板按评分项的 `name` 指定降本策略，返回结果仍使用该项的 `id`。将 `{{项目输入}}`、`{{BOM}}`、`{{当版 Rubric}}` 分别替换为 `query`、`bom_text` 和该题完整的 `rubrics` JSON。英文译文对应的占位符为 `{{query}}`、`{{bom_text}}`、`{{rubrics}}`。

每次只评一份方案。按六个字段的顺序将方案转为 Markdown，按句切分正文并从 `[1]` 起连续编号，保留编号与原文的对应关系。将结果填入 `{{方案}}`（英文版为 `{{proposal}}`）。核查证据后，将返回的 `items` 转为以 `id` 为键、`score` 为值的对象，再按方案顺序整理为 [ratings.json](examples/ratings.json)。

## 运行智能体

### 准备输入

仅向智能体提供 `task["task_instruction"]` 和 Excel 格式的 BOM。任务指令已包含 `query`。使用 Hugging Face 示例中的 `bom_path`，或相对于本地仓库根目录的 `task["bom_file"]`，将 BOM 文件挂载到 `/app/data/bom.xlsx`。请将评分细则和评分示例保存在智能体工作区之外。

### 按推荐顺序提交五份方案

使用任务指定的语言，遵守任务约束，按推荐程度从高到低排列五份方案。每份方案都需说明设计、成本和验证计划。

- 描述技术变更及其实施步骤。
- 比较变更前后的成本，计入工装费用及其他支出，计算净节省额，并说明是否达到降本目标。
- 标明有待验证的假设，说明如何逐项测试受影响的功能。

将包含五个对象的 JSON 数组以 UTF-8 编码写入 `/results/solutions.json`。每个对象必须包含且仅包含[提交模板](examples/solutions.template.json)中的六个字段。

|字段|取值要求|
|---|---|
|`title`、`summary`、`current_state`、`problem_identification`、`solution`|每个字段均为非空字符串|
|`implementation_steps`|按执行顺序排列的非空数组，每个元素均为非空字符串|

再次使用同一输出路径前，请按 `case_id` 分别保存各项任务的输出。如果在容器外运行，请将任务指令和校验命令中的路径改为本地文件的实际路径。

## 运行评测

在仓库根目录下运行以下命令。

### 1. 校验提交格式

```bash
python3 evaluation/validate.py /results/solutions.json
```

### 2. 逐份评审方案

向指定的评审模型提供任务书、BOM、方案和评分细则。模型对每份方案逐条评分，每条细则只能选取一个允许的分值。参照[示例格式](examples/ratings.json)，将评分保存到 `ratings.json`。

### 3. 汇总评分

```bash
python3 evaluation/score.py ratings.json --full
```

脚本将模型给出的各项评分汇总为方案得分，再对每项任务的五份方案得分取平均值，得到任务得分。最后，对各项任务的得分取平均值，得到基准评测的最终得分。

使用 `--full` 时，必须包含全部 204 项任务。省略该参数即可只统计部分任务的结果。

### 评分脚本的输出

|字段|含义|
|---|---|
|`mean_task_score`|所有纳入评测的任务的最终平均分（0–100 分）|
|`by_language`|按语言分别计算的任务平均分|
|`task_score`|单项任务得分（0–100 分）|
|`overall`|换算到 0–1 范围的任务得分，计算方式为 `task_score / 100`|
|`function`|五份方案的工程约束平均评分|
|`cost_reduction`|五份方案的降本策略平均评分|

对于格式正确但未通过有效性检查的方案，`function` 和 `cost_reduction` 均保留其相应评分。

### 可选示例

以下命令用于校验提交模板，并使用模拟评分测试汇总功能。两条命令均不会调用评审模型。

```bash
python3 evaluation/validate.py examples/solutions.template.json
python3 evaluation/score.py examples/ratings.json
```

## 许可协议

### 数据与文档

DeepCost Bench 的数据文件、任务指令、评分细则、BOM 文件、示例及中英文两份 README 均采用[知识共享署名-非商业性使用 4.0 国际许可协议（CC BY-NC 4.0）](LICENSE)。你可以出于非商业目的分享和改编这些材料。分享时，请适当署名，附上[许可协议链接](https://creativecommons.org/licenses/by-nc/4.0/)，并注明是否做过修改。商业使用需另行获得许可。

### 评测脚本

[evaluation/score.py](evaluation/score.py) 和 [evaluation/validate.py](evaluation/validate.py) 采用 [MIT 许可协议](evaluation/LICENSE)，允许商业使用。所有软件副本或包含软件实质性部分的副本均须保留版权声明和许可声明。MIT 许可协议仅适用于这两个脚本。
