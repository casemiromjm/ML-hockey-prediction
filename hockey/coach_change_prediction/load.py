import pandas as pd

from hockey.shared import load_nhl_teams, load_supporting_tables

def load(min_year: int) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    teams = load_nhl_teams(min_year=min_year)
    supporting_tables = load_supporting_tables(
        min_year=min_year,
        stats=["Coaches", "AwardsCoaches"],
        include_master=False,
    )

    return teams, supporting_tables
