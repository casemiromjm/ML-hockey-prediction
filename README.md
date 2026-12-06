# Hockey Prediction Tool

Project developed in the scope of Machine Learning (2026/27) course following the CRISP-DM technique

## Tools

The project uses [`uv`](https://docs.astral.sh/uv/) for managing dependencies. For running the project with it do:

```sh
uv sync             # this is not fully mandatory since the run command does that under the hood

uv run main.py [--test-season TEST_SEASON]
```

The penalty minutes (PIM) prediction also saves one row per player to `predictions/pim_<season>.csv`.
Use `--test-season 2010` to predict the test season released by the lecturers (`hockey_test_season/`).

In case you don't have uv and want to old pip:

```sh
python3 -m venv .venv

pip install -r requirements.txt

source .venv/bin/activate

python3 main.py [--test-season TEST_SEASON]
```

 ## Libraries
numpy, pandas, matplotlib, seaborn, scikit-learn (same stack as the course labs), ipykernel
