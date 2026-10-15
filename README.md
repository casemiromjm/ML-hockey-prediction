# Hockey Prediction Tool

Project developed in the scope of Machine Learning (2026/27) course following the CRISP-DM technique

## Tools

The project uses [`uv`](https://docs.astral.sh/uv/) for managing dependencies. For running the project with it do:

```sh
uv sync             # this is not fully mandatory since the run command does that under the hood

uv run main.py
```

In case you don't have uv and want to old pip:

```sh
python3 -m venv .venv

pip install -r requirements.txt

source .venv/bin/activate

python3 main.py
```

 ## Libraries
   numpy, pandas, matplotlib, seaborn, scikit-learn (same stack as the course labs), ipykernel 


## Dates
- W2 & W3 (05/10): Business Understading & Data Understanding
- W4: Data Preparation (next class)
- Evaluation Checkup : Semana após semana FEUP
