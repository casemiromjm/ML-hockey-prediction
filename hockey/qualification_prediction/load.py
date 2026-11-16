"""
Load datasets for predicting the regular season qualification
"""

import pandas as pd

import hockey.constants as CONSTANTS
from hockey.shared import load_nhl_teams, load_supporting_tables

def load() -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    """
    Load teams and supporting tables
    """
    min_year: int = CONSTANTS.REGULAR_SEASON_PREDICTION_START_YEAR - 1
    teams = load_nhl_teams(min_year=min_year)
    supporting_tables = load_supporting_tables(
        min_year=min_year,
        stats=["Scoring", "Goalies", "Coaches", "TeamsPost"],
        include_master=True,
    )

    return teams, supporting_tables
