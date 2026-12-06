# Notebooks

The project follows **CRISP-DM**. The notebooks document the analysis and the decisions of each phase; the final
models live in `hockey/` and run with `uv run main.py`.

| CRISP-DM phase | Where | What it covers |
|---|---|---|
| 1. Business Understanding | [`docs/NOTES.md`](../docs/NOTES.md) | Objectives, client questions, data mining goals, metrics and baselines |
| 2. Data Understanding | [`01_league_structure.ipynb`](01_league_structure.ipynb) | How the NHL changed over time → which seasons to use for each task |
| | [`03_data_understanding.ipynb`](03_data_understanding.ipynb) | Tables used, data quality (6 dimensions), exploration with statistical tests, PCA, key findings |
| 3. Data Preparation | [`04_data_preparation.ipynb`](04_data_preparation.ipynb) | Integration, cleaning, outliers, normalisation, redundancy, imputation and feature selection experiments |
| 4. Modeling + 5. Evaluation, task (b) | [`02_coach_change_modeling.ipynb`](02_coach_change_modeling.ipynb) | Temporal split, baseline, 4 models, tuning, rolling evaluation over 19 seasons, Wilcoxon test, feature importance, overfitting |
| 4. Modeling + 5. Evaluation, task (a) | [`06_qualification_modeling.ipynb`](06_qualification_modeling.ipynb) | Temporal split, baseline, 10 models, tuning, rolling evaluation over 8 seasons (2000–2008), Wilcoxon test, Ridge coefficients & permutation importance, overfitting, held-out 2009 test, data scope confirmation (1990+) |
| 4. Modeling + 5. Evaluation, task (c) | [`05_pim_modeling.ipynb`](05_pim_modeling.ipynb) | PIM exploration, player features, temporal split, baseline, 5 models (raw and log target), tuning, rolling evaluation over 10 seasons, Wilcoxon tests, feature importance, overfitting, data scope, 2010 predictions |
| 6. Deployment | `hockey/`, `main.py`, slides in `docs/` | Final predictions for any season (`--test-season`) |

**Reading order:** `01` → `03` → `04` → `06` → `02` → `05`. The numbers follow the order in which the notebooks were created,
not the CRISP-DM order. CRISP-DM is iterative: later notebooks check decisions taken earlier
(e.g. `02`, section 8, confirms the data scope chosen in `01`).

## How to run
From the project root: `uv sync`, then open the notebooks with the project's `.venv` kernel (`just notebooks` also works).
Every notebook runs top to bottom (Restart → Run All).

## Figures
Each notebook saves its plots in `figures/<notebook name>/`, for the slides.
