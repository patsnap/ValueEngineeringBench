<h1 align="center">ValueEngineeringBench (VEB)</h1>

<p align="center">
  <strong>English</strong> · <a href="README.zh.md">简体中文</a> ·
  <a href="https://huggingface.co/collections/PatSnap/valueengineeringbench-6b28e28c4ef2c41aa1ebd227">🤗 Hugging Face collection</a>
</p>

ValueEngineeringBench evaluates how AI agents solve real-world engineering tasks. The first scenario, **CostReduction V1.0**, asks agents to reduce the cost of a household appliance component while preserving product functions.

| Scenario | Test cases | Languages | Inputs | Required output | Hugging Face |
| --- | ---: | --- | --- | --- | --- |
| [CostReduction](CostReduction/) | 204 | 150 Chinese, 54 English | Cost request and Excel BOM | Five ranked proposals per case | [🤗 View](https://huggingface.co/datasets/PatSnap/CostReduction) |

**[CostReduction v1.0 Evaluation Results](CostReduction/README.md#evaluation-results)**

## Data distribution

CostReduction provides a single test split. Chinese and English cases cover different products. Each case pairs a cost-reduction request with an Excel workbook(BOM) and calls for five proposals.

| Language | Cases | Proposals | Proposal Validity Criteria | Cost Reduction Strategy Criteria | Engineering Constraint Criteria | Rubric entries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Chinese | 150 | 750 | 300 | 150 | 1,713 | 2,163 |
| English | 54 | 270 | 108 | 54 | 559 | 721 |
| Total | 204 | 1,020 | 408 | 204 | 2,272 | 2,884 |

## Evaluation metrics and rubrics

Each case has 13–18 rubrics. Counts include shared rubrics once per case. Reviewers grade each proposal independently, yielding 14,420 judgments for a complete set of valid submissions.

- **Proposal Validity** requires an explicit, actionable technical change. Failing either check gives the proposal zero points.
- **Cost Reduction Strategy** assesses how the proposed engineering change generates savings (50%).
- **Engineering Constraints** assesses how well the proposal meets 10–15 product-specific requirements (50%, averaged across criteria).

Each case averages five proposal scores, with zero for missing or invalid proposals. The benchmark score is the mean across all 204 cases. See the [CostReduction judge prompt and scoring rules](CostReduction/README.md#evaluation).

## Directory structure

| Path | Contents |
| --- | --- |
| [CostReduction/](CostReduction/) | Task definition, schema, examples and evaluation protocol |
| [data/test.jsonl](CostReduction/data/test.jsonl) · [Parquet](CostReduction/data/test.parquet) | Requests, complete task prompts, BOM references and rubrics |
| [asset/](CostReduction/asset/) | 204 Excel workbooks |
| [examples/](CostReduction/examples/) | Submission template and synthetic ratings |
| [evaluation/](CostReduction/evaluation/) | Format validator and rating aggregator |

## Release

This repository mirrors [PatSnap’s CostReduction snapshot](https://huggingface.co/datasets/PatSnap/CostReduction/tree/39ada4141a6bbf5ae522d6a7b58091dca14790d5). The scenario READMEs include an adapted judge prompt, updated paths and refreshed checksums. Run `python3 -m unittest discover -s tests -v` to verify the release and examples.

## License and disclaimer

Project code and root documentation use the [MIT license](LICENSE). CostReduction data, workbooks, examples and scenario documentation use [CC BY-NC 4.0](CostReduction/LICENSE). The [evaluation scripts](CostReduction/evaluation/LICENSE) use MIT. Retain attribution to PatSnap and identify modifications when redistributing the data.

VEB data and AI-generated proposals may contain errors or omissions. Scores do not certify product safety or guarantee savings. Independently review and test proposals before production use. Read the [full disclaimer](DISCLAIMER.md) before using VEB.

Copyright (c) 2026 PatSnap.
