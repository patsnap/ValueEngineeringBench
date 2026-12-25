<h1 align="center">ValueEngineeringBench (VEB)</h1>

<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> ·
  <a href="https://huggingface.co/collections/PatSnap/valueengineeringbench-6b28e28c4ef2c41aa1ebd227">🤗 Hugging Face 数据集合集</a>
</p>

ValueEngineeringBench 评测 AI 智能体解决真实工程问题的能力。首个场景 **CostReduction v1.0** 要求智能体在保持家电产品功能的前提下，降低指定零部件的成本。

| 场景 | 测试任务 | 语言 | 输入 | 输出 | Hugging Face |
| --- | ---: | --- | --- | --- | --- |
| [CostReduction 家电降本](CostReduction/README.zh.md) | 204 | 中文 150，英文 54 | 降本需求和 Excel 物料清单 | 每题 5 个按推荐顺序排列的方案 | [🤗 查看](https://huggingface.co/datasets/PatSnap/CostReduction) |

**[CostReduction v1.0 评测结果](CostReduction/README.zh.md#评测结果)**

以 [DC-0061](CostReduction/asset/DC-0061_BOM.xlsx) 为例，新风机室外进风管的成本需降低至少 10%。方案还需说明改动对通风、密封和耐候性的影响，以及如何验证节约额。

## 数据分布

CostReduction 仅提供测试集。中文和英文任务覆盖不同产品，题目数量按独立的降本需求统计。每题包含一份 Excel 物料清单，要求提交五个方案。

| 语言 | 任务 | 方案 | 方案有效性标准 | 降本策略标准 | 工程约束标准 | 评分条目 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 中文 | 150 | 750 | 300 | 150 | 1,713 | 2,163 |
| 英文 | 54 | 270 | 108 | 54 | 559 | 721 |
| 合计 | 204 | 1,020 | 408 | 204 | 2,272 | 2,884 |

## 评分标准

每题有 13 至 18 条评分标准。表中按题统计，通用项在每题重复计入。评审者对每个方案独立判分，完整评测共需作出 14,420 次逐项判断。

- **方案有效性**考查技术改动是否明确、是否可实施。任一项未通过，该方案得零分。
- **降本策略**考查方案通过何种工程改动实现节约，占 50%。
- **工程约束**考查方案是否满足该产品的 10 至 15 项具体要求，各项均分占 50%。

每题取五个方案的平均分，缺失或无效的方案计零分。基准总分为 204 题的算术平均分。详见 [CostReduction 评审提示词与计分规则](CostReduction/README.zh.md#评测方法)。

## 目录结构

| 路径 | 内容 |
| --- | --- |
| [CostReduction/](CostReduction/README.zh.md) | 任务定义、字段说明、示例和评测方法 |
| [data/test.jsonl](CostReduction/data/test.jsonl) · [Parquet](CostReduction/data/test.parquet) | 每条记录包含原始需求、完整任务提示词、BOM 引用和评分标准 |
| [asset/](CostReduction/asset/) | 204 份 Excel 工作簿 |
| [examples/](CostReduction/examples/) | 方案提交模板和模拟评分 |
| [evaluation/](CostReduction/evaluation/) | 输出格式校验和评分汇总脚本 |

## 版本说明

本仓库采用 [PatSnap 发布的 CostReduction 快照](https://huggingface.co/datasets/PatSnap/CostReduction/tree/39ada4141a6bbf5ae522d6a7b58091dca14790d5)。场景说明已调整文件名和路径，补充了评审提示词，并更新了校验值。执行 `python3 -m unittest discover -s tests -v` 可校验数据和示例。

## 许可和免责声明

项目代码及根目录文档采用 [MIT](LICENSE)。CostReduction 数据、工作簿、示例和场景说明采用 [CC BY-NC 4.0](CostReduction/LICENSE)，[评分脚本](CostReduction/evaluation/LICENSE)采用 MIT。再分发数据时须保留 PatSnap 署名并注明修改。

VEB 数据和 AI 生成的方案可能存在错误或遗漏。评测得分不能证明产品安全，也不保证实际降本效果。工程方案投入生产前须独立审查和测试。使用 VEB 前，请阅读[完整免责声明](DISCLAIMER.zh.md)。

版权所有 (c) 2026 PatSnap。
