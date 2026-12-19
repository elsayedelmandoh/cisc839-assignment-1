# CISC839 Assignment 1 -- Review Effort Analysis of Agentic Pull Requests

## Table of Contents

- [Overview](#overview)
- [Key features](#key-features)
- [Setup](#setup)
- [Usage](#usage)
- [Deliverables](#deliverables)
- [References](#references)
- [Contributing](#contributing)
- [Author](#author)

## Overview

Code reviewers spend significant effort on agentic (AI-authored) pull requests, but it is unclear whether that effort differs from human-authored PRs. This project analyzes 27,640 merged PRs from the AIDev-pop dataset (MSR'26 mining challenge) to answer: do agentic PRs require more review effort than human PRs?

The pipeline runs five staged analyses -- RQ refinement, EDA, hypothesis testing, OLS regression, and a GenAI-augmented reanalysis -- using standard statistical methods (Mann-Whitney U, Cliff's delta, statsmodels OLS) on real GitHub PR data.

The analysis finds agentic PRs merge significantly faster overall (p < 0.001, Cliff's delta = -0.581), with Copilot as the sole exception, requiring more review effort than human PRs by all three measures. The GenAI-augmented pipeline (Part 3) adds task-type controls, reducing omitted variable bias and increasing model R-squared from 0.142 to 0.156.

## Key features

- **End-to-end pipeline:** Five notebooks cover RQ refinement, EDA, hypothesis testing, regression, and summary -- each notebook is independently runnable after setup.
- **Non-parametric testing with effect size:** Mann-Whitney U + Cliff's delta reported for overall and per-agent comparisons, with Bonferroni correction for multiple tests.
- **OLS regression with model comparison:** Two baseline models (binary + per-agent) and three GenAI-augmented models, with model design rationale and diagnostic notes (Jarque-Bera).
- **Honest data limitations:** Human PR review data is structurally absent in AIDev; the report documents the fillna(0) directional bias and proposes the correct fix.
- **Reproducible replication package:** All notebooks, source code, preprocessed data, and AI prompt log packaged in a single zip.

Weights & Biases: [review-effort-agentic-vs-human-prs](https://forge.coreweave.com/wandb/elsayedelmandoh7/review-effort-agentic-vs-human-prs) - the logged run.

## Setup

### 0. Prerequisites

- [Git](https://git-scm.com/)
- [Anaconda](https://www.anaconda.com/) or Miniconda
- Python 3.12

### 1. Clone the repository

```bash
git clone https://github.com/elsayedelmandoh/cisc839-review-effort-agentic-vs-human-prs
cd cisc839-assignment-1
```

### 2. Create conda environment

```bash
conda create -n dataqueens python=3.12 -y
conda activate dataqueens
conda install pip -y
pip install -r requirements.txt
```

### 3. Environment variables

Create a `.env` file at the project root (see `.env.example` for required keys):

```bash
HF_TOKEN=your_huggingface_token_here
```

A Hugging Face token is required to download the AIDev-pop dataset in `00-quickstart.ipynb`.

## Usage

Run the notebooks in order:

```bash
jupyter notebook
```

| Notebook | Task |
|----------|------|
| `00-quickstart.ipynb` | Pipeline setup -- loads raw AIDev-pop tables and saves `data/analysis_ready_prs.parquet`. **Run this first.** |
| `01-part2-task1-refine-research-question.ipynb` | RQ refinement, metric selection, scope definition |
| `02-part2-task2-exploratory-data-analysis.ipynb` | EDA -- 3 visualizations + descriptive stats table |
| `03-part2-task3-hypothesis-testing.ipynb` | Mann-Whitney U + Cliff's delta, per-agent Bonferroni |
| `04-part2-task4-regression-analysis.ipynb` | OLS regression -- binary and per-agent models |
| `05-part2-task5-summary.ipynb` | Key findings + limitations |
| `06-part3-task1-ai-usage.ipynb` | AI usage documentation (Part 2 vs Part 3 roles) |
| `07-part3-task2-comparison.ipynb` | GenAI-augmented pipeline -- task-type + log-stars controls |
| `08-bonus.ipynb` | Non-trivial AI mistake analysis (fillna directional bias) |

## Deliverables

```
docs/02-deliverables/
  A1_Report_elmandoua_elsayed.pdf          -- 4-page report (font 11)
  A1_Replication_Elmandoua_elsayed.zip     -- replication package (notebooks + excel log)
  AI_Prompt_Log_Elmandoua_elsayed.xlsx     -- ai prompt log (purpose, prompt, how used)
```

## References

Full references are in [`docs/00-assignment1/01-references.md`](docs/00-assignment1/01-references.md).

| # | Reference |
|---|-----------|
| [1] | Hao Li et al. *AIDev: Studying AI Coding Agents on GitHub*. arXiv:2602.09185. [Dataset](https://huggingface.co/datasets/hao-li/AIDev) |
| [2] | Hao Li et al. *The Rise of AI Teammates in Software Engineering (SE) 3.0*. arXiv:2507.15003 |
| [3] | *Understanding Dominant Themes in Reviewing Agentic AI-Authored Code* (paper 05, MSR'26). arXiv:2601.19287 |
| [4] | CISC839 Assignment 1 spec. Queen's University, 2026 |

## Kaggle Notebook

Kaggle notebook: https://www.kaggle.com/code/elsayedelmandoh/review-effort-agentic-vs-human-prs - the review-effort comparison, the effect sizes and the two OLS models, run end to end on Kaggle.

## Contributing

Contributions are welcome. To contribute:

1. Fork the repository.
2. Create a branch (`git checkout -b feature/my-change`).
3. Commit with clear messages (`git commit -m 'add some feature'`).
4. Push to your fork (`git push origin feature/my-change`).
5. Open a pull request.

## Author

Elsayed Elmandoh - NLP/LLM Engineer - [elsayedelmandoh.github.io](https://elsayedelmandoh.github.io/)
