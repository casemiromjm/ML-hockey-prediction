"""
Load datasets for predicting the regular season qualification
"""

import pandas as pd

import hockey.constants as CONSTANTS
from hockey.shared import load_nhl_teams, load_supporting_tables, append_test_season

def load(min_year: int) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    """
    Load teams and supporting tables
    """
    teams = load_nhl_teams(min_year=min_year)
    supporting_tables = load_supporting_tables(
        min_year=min_year,
        stats=["Scoring", "Goalies", "Coaches", "TeamsPost"],
        include_master=True,
    )

    new_teams, new_sup = append_test_season(teams, supporting_tables, CONSTANTS.TEST_YEAR)

    return new_teams, new_sup
