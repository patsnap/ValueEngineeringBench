<h1 align="center">EngineeringAgentBench (EAB)</h1>

<p align="center">
  <strong>English</strong> · <a href="README.zh.md">简体中文</a> ·
  <a href="https://huggingface.co/collections/PatSnap/engineeringagentbench-6b28e28c4ef2c41aa1ebd227">🤗 Hugging Face collection</a>
</p>

EngineeringAgentBench evaluates how AI agents solve real-world engineering tasks. The first scenario, **DeepCost**, asks agents to reduce the cost of a household appliance component while preserving product functions.

| Scenario | Test cases | Languages | Inputs | Required output | Hugging Face |
| --- | ---: | --- | --- | --- | --- |
| [DeepCost](deepcost-bench/) | 204 | 150 Chinese, 54 English | Cost request and Excel BOM | Five ranked proposals per case | [🤗 View](https://huggingface.co/datasets/PatSnap/deepcost-bench) |

**[📊 View DeepCost results and rankings for 18 model and agent framework combinations](deepcost-bench/README.md#evaluation-results)**

For example, [DC-0061](deepcost-bench/asset/DC-0061_BOM.xlsx) asks for a 10% cost reduction on an outdoor air intake duct. A proposal should explain how the change affects airflow, sealing and weather resistance, and how to verify its savings.

## Data distribution

DeepCost provides a single test split. Chinese and English cases cover different products. Each case pairs a cost-reduction request with an Excel workbook and calls for five proposals.

| Language | Cases | Proposals | Proposal Validity Criteria | Cost Reduction Strategy Criteria | Engineering Constraint Criteria | Rubric entries |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Chinese | 150 | 750 | 300 | 150 | 1,713 | 2,163 |
| English | 54 | 270 | 108 | 54 | 559 | 721 |
| Total | 204 | 1,020 | 408 | 204 | 2,272 | 2,884 |

## Evaluation metrics and rubrics

Each case has 13–18 criteria. Counts include shared criteria once per case. Reviewers grade each proposal independently, yielding 14,420 judgments for a complete set of valid submissions.

- **Proposal Validity** requires an explicit, actionable technical change. Failing either check gives the proposal zero points.
- **Cost Reduction Strategy** assesses how the proposed engineering change generates savings (50%).
- **Engineering Constraints** assesses how well the proposal meets 10–15 product-specific requirements (50%, averaged across criteria).

Each case averages five proposal scores, with zero for missing or invalid proposals. The benchmark score is the mean across all 204 cases. See the [DeepCost judge prompt and scoring rules](deepcost-bench/README.md#evaluation).

## Directory structure

| Path | Contents |
| --- | --- |
| [deepcost-bench/](deepcost-bench/) | Task definition, schema, examples and evaluation protocol |
| [data/test.jsonl](deepcost-bench/data/test.jsonl) · [Parquet](deepcost-bench/data/test.parquet) | Requests, complete task prompts, BOM references and rubrics |
| [asset/](deepcost-bench/asset/) | 204 Excel workbooks |
| [examples/](deepcost-bench/examples/) | Submission template and synthetic ratings |
| [evaluation/](deepcost-bench/evaluation/) | Format validator and rating aggregator |

## Release and license

This repository mirrors [PatSnap’s DeepCost snapshot](https://huggingface.co/datasets/PatSnap/deepcost-bench/tree/6450f3f4a22a37322c64172bdf04f29ea8653ac0). The scenario READMEs include an adapted judge prompt, updated paths and refreshed checksums. Run `python3 -m unittest discover -s tests -v` to verify the release and examples.

Project code and root documentation use the [MIT license](LICENSE). DeepCost data, workbooks, examples and scenario documentation use [CC BY-NC 4.0](deepcost-bench/LICENSE). The [evaluation scripts](deepcost-bench/evaluation/LICENSE) use MIT. Retain attribution to PatSnap and identify modifications when redistributing the data. Engineering proposals require independent testing before production use.
