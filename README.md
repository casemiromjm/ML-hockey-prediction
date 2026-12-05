# Hockey Prediction Tool

Project developed in the scope of Machine Learning (2026/27) course following the CRISP-DM technique

## Tools

The project uses [`uv`](https://docs.astral.sh/uv/) for managing dependencies. For running the project with it do:

```sh
uv sync             # this is not fully mandatory since the run command does that under the hood

uv run main.py [--test-season TEST_SEASON] [--no-retrain]
```

The penalty minutes (PIM) prediction also saves one row per player to `predictions/pim_<season>.csv`.
Use `--test-season 2010` to predict the test season released by the lecturers (`hockey_test_season/`).

In case you don't have uv and want to old pip:

```sh
python3 -m venv .venv

pip install -r requirements.txt

source .venv/bin/activate

python3 main.py [--test-season TEST_SEASON] [--no-retrain]
```

 ## Libraries
   numpy, pandas, matplotlib, seaborn, scikit-learn (same stack as the course labs), ipykernel 


## Planning

Methodology: **CRISP-DM**. Tasks, owners and deadlines are tracked in the
[GitHub Project](https://github.com/users/joseferreira02/projects/1).
Decisions and their justification are logged in [`docs/NOTES.md`](docs/NOTES.md).

| Week | Dates | CRISP-DM phase | Focus |
|---|---|---|---|
| W1 | 12/10 – 16/10 | Business Understanding | Goals, targets, data scope, environment |
| W2 | 19/10 – 23/10 | Data Understanding | Data description, EDA, data quality |
| W3 | 26/10 – 30/10 | Data Preparation | Integration, missing values, outliers |
| W4 | 02/11 – 06/11 | Data Preparation | Feature engineering, temporal validation |
| W5 | 09/11 – 13/11 | Modeling | (a) Ranking |
| W6 | 16/11 – 20/11 | Modeling | (b) Coach change |
| W7 | 23/11 – 27/11 | Evaluation | Task (c), model comparison, interpretation |
| W8 | 30/11 – 04/12 | Deployment | Slides, reproducibility, submission |

**Final submission:** 04/12/2026, 23:59 (Moodle).
