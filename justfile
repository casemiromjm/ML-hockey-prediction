_default:
    @just -l

run:
    @uv run main.py

notebooks:
    @uv run --with jupyter jupyter lab notebooks/

dep:
    @uv export --no-hashes --no-dev --no-emit-project -o requirements.txt
