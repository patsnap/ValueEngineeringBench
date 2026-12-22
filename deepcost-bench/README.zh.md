# DeepCost Bench：评测 AI 智能体在功能约束下的家电降本能力

简体中文 · [English](README.md) · [Parquet](data/test.parquet) · [JSONL](data/test.jsonl) · [评分脚本](evaluation/score.py)

DeepCost Bench 是 **[EngineeringAgentBench（EAB）](https://huggingface.co/collections/PatSnap/engineeringagentbench-6b28e28c4ef2c41aa1ebd227)**的一部分，关注一个实际问题。**给定一份物料清单（BOM）和一个零部件降本目标，AI 智能体能否提出五项可落地的改进方案，并说明每项方案会如何影响产品功能？**

基准共包含 204 项任务。每项任务都配有专家提供的降本需求和 Excel 工作簿，以及用于逐一评审方案的评分标准。评测从方案有效性、降本策略和功能完整性三个维度对方案评分。实际节省的成本和量产表现仍需另行验证。

## 数据来源

全部 204 个任务的降本需求（Query）和物料清单（BOM）均由 PatSnap 内部专家提供。

## 任务说明

以 `DC-0061` 为例，家用新风机年产 30,000 台，室外进风管的参考单价为 13.96 元，目标是将进风管成本降低至少 10%。仅可调整进风管自身的材料、结构或制造工艺。每份方案都应说明如何保持风量、密封性、耐候性和安装兼容性，并分析改动对压降及结露风险的影响。

1. 将 `task_instruction` 作为提示词，其中已包含 `query`，无需重复添加。将 `bom_file` 指向的工作簿挂载到任务环境的 `/app/data/bom.xlsx`。仅向智能体提供任务指令和输入材料，评分标准 `rubrics` 和评分示例另行保存。
2. 按推荐程度从高到低排列五份方案。说明具体改动、改动前后的成本、工装及相关费用、净节省额、目标达成情况和验证步骤。将缺乏依据的假设标为“待验证”。遵守各项任务的约束和语言要求。
3. 将 JSON 数组以 UTF-8 编码写入 `/results/solutions.json`。每份方案必须恰好包含六个字段。`title`、`summary`、`current_state`、`problem_identification` 和 `solution` 均须为非空字符串。`implementation_steps` 须为按执行顺序排列的非空数组，每个元素均须为非空字符串。

[输出结构模板](examples/solutions.template.json) 仅演示格式。无容器时可替换输入和输出路径。仅使用 `bom_text` 的纯文本测试需单独说明，文本无法完整呈现 Excel 的公式、布局和格式。

## 数据分布

|语言|任务|方案有效性|降本策略|功能完整性|评分项总数|
|---|---:|---:|---:|---:|---:|
|中文|150|300|150|1,713|2,163|
|英文|54|108|54|559|721|
|合计|204|408|204|2,272|2,884|

|每项任务的评分项数量|13|14|15|16|17|18|
|---|---:|---:|---:|---:|---:|---:|
|任务数|91|38|56|4|5|10|

完整一轮共 1,020 个方案。全部有效时需作出 14,420 次单项评分。

## 文件与字段

`data/test.parquet` 和 `data/test.jsonl` 表示同一份数据，每行一个任务，任选其一。`asset/` 保存 204 份工作簿。编号稳定但不连续。

|字段|类型|含义|
|---|---|---|
|`case_id`|string|任务标识，例如 `DC-0061`|
|`language`|string|任务语言 zh 或 en|
|`product`|string|产品名称，使用任务对应的语言（中文或英文）|
|`component`|string|降本目标零部件名称|
|`query`|string|原始降本需求|
|`task_instruction`|string|含需求、输出要求及环境路径的完整指令|
|`bom_file`|string|相对于仓库根目录的工作簿路径|
|`bom_text`|string|工作簿的文本表示，便于检索与评审|
|`solution_count`|int|固定为 5|
|`rubrics`|list of objects|按编号排序的评分标准|

每个评分项包含 `id`、`code`、`name`、`description` 和 `levels`。提交评分时使用 `id`（如 `rubric-001`），`code`（如 `R01`）用于展示。`levels` 中的每个评分档位包含数值 `score` 和判定条件 `description`。同一功能完整性评分项 ID 在不同任务中可能对应不同功能。

## 快速开始

以下 Python 示例可分别运行。前三个示例使用 `datasets` 和 `huggingface_hub`。

```bash
python -m pip install datasets huggingface_hub
```

### 1. 从 Hugging Face 在线加载（推荐）

```python
from datasets import load_dataset

ds = load_dataset("PatSnap/deepcost-bench", split="test")
assert len(ds) == 204
task = next(row for row in ds if row["case_id"] == "DC-0061")
print(task["case_id"], task["bom_file"])
```

### 2. 从本地 Parquet 加载

在下载或解压后的仓库根目录运行，无需连接 Hugging Face。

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

### 3. 下载指定任务的 BOM 工作簿

加载数据集会得到 `bom_text` 和工作簿相对路径 `bom_file`。原始 Excel 文件需单独下载。替换 `case_id` 即可选择其他任务。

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

### 4. 从本地 JSONL 读取单个任务

在仓库根目录运行，仅需 Python 3 标准库。

```python
import json
from pathlib import Path

with open("data/test.jsonl", encoding="utf-8") as f:
    task = next(row for row in map(json.loads, f) if row["case_id"] == "DC-0061")
assert task["case_id"] == "DC-0061"
assert Path(task["bom_file"]).is_file()
print(task["component"], task["bom_file"])
```

## 评审与计分

评审人员应对照需求和 BOM，检查每份方案的具体改动和实施步骤，按各项评分标准选择允许的分值。保留评分理由、原文依据和验证条件，以便复核。汇总前须补齐缺失的评分。

|编号|维度|可选分值|
|---|---|---|
|`R01`|方案有效性（技术改动明确）|0、1|
|`R02`|方案有效性（改动可操作）|0、1|
|`R03`|降本策略|0、0.5、0.8、1|
|`R04` 起|功能完整性（10 至 15 项产品功能）|0、0.5、1|

`R01` 和 `R02` 均为 1 时，**单方案得分 = 50 × 降本策略得分 + 50 × 功能完整性各项均分**。任一方案有效性评分项为 0，该方案得 0 分。

每项任务按提交顺序取前 5 个方案，缺失或格式无效的方案计 0 分。总分始终除以 5。例如，只有 4 个有效方案且各得 100 分时，该任务得 80 分。

|输出字段|含义|
|---|---|
|`task_score`|该任务得分，范围为 0 至 100|
|`overall`|该任务得分除以 100，范围为 0 至 1|
|`function`|五个方案的功能完整性得分均值，保留格式有效但未通过方案有效性检查的方案的原始功能完整性得分|
|`cost_reduction`|五个方案的降本策略得分均值，同样保留格式有效但未通过方案有效性检查的方案的原始分。该指标不代表实际降本比例|

### 输出格式校验与评分示例

评测分为三个步骤。先用 `validate.py` 校验提交格式，再由人工或独立评审模型对每份方案逐项打分，最后用 `score.py` 汇总已有评分。两个脚本均不评判方案的工程质量。

在仓库根目录运行以下两个独立示例。第一条命令检查提交模板，第二条命令汇总模拟评分。

```bash
python3 evaluation/validate.py examples/solutions.template.json
python3 evaluation/score.py examples/ratings.json
```

在[评分样例](examples/ratings.json)中，每个 `case_id` 对应一个按方案提交顺序排列的评分对象数组。每个对象将全部评分项的 `id` 映射到各自允许的分值。仅对缺失或确认无效的方案使用 `null` 占位。评分不完整或分值不在允许的档位内时，脚本会报错。

完整评测时，使用 `python3 evaluation/score.py ratings.json --full` 要求评分文件覆盖全部 204 项任务。`mean_task_score` 为所有纳入评测的任务的等权平均分，`by_language` 分别给出各语言组的平均分。

## 结果解读

**工程评测范围。** 高分表明方案满足了较多列明的标准。请逐项查看功能完整性评分，确认是否有必备要求未得到满足。`cost_reduction` 字段衡量降本策略，得分为 0.8 并不意味着节省了 80% 的成本。实际效果需要通过供应商报价、样机测试和量产验证来确认。

**输入保真度。** 文本形式的 BOM 可能缺失公式、布局和格式。仅使用文本的智能体评测结果应与使用工作簿的结果分开报告。分别记录评审人员和智能体可获取的证据。如果某项成本估算依赖文本中缺失的公式，且能获取原始工作簿，请查阅原件并记录相关工作表和单元格。否则，请将该估算标记为“未经验证”。

**可比性。** 请报告任务覆盖情况、可用工具、评判器设置和评审流程。解读各语言组的汇总结果时，应考虑产品构成的差异。由于评分标准已公开，盲评应另用未公开的案例。上文示例用于演示文件处理和评分汇总，无法据此估计模型表现或评审人员之间的一致性。

## 许可协议

**数据与文档**　DeepCost Bench 的数据文件、任务指令、评分标准、BOM 工作簿、示例及中英文 README 采用 [CC BY-NC 4.0（署名—非商业性使用 4.0 国际）](LICENSE)。在许可范围内，您可以出于非商业目的分享和改编这些材料。分享时请注明来源、提供[许可链接](https://creativecommons.org/licenses/by-nc/4.0/)并标明所做的修改。商业用途需另行取得授权。

**评分脚本**　[evaluation/score.py](evaluation/score.py) 和 [evaluation/validate.py](evaluation/validate.py) 采用 [MIT 许可](evaluation/LICENSE)，允许商业使用。分发脚本副本或其实质性部分时，请保留版权声明和许可声明。MIT 许可仅适用于这两个脚本。
