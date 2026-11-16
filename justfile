_default:
    @just -l

run:
    @uv run main.py

notebooks:
    @uv run --with jupyter jupyter lab notebooks/
