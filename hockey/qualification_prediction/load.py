"""
Load datasets for predicting the regular season qualification
"""

import pandas as pd

from hockey.constants import DATA_DIR

def load_data() -> pd.DataFrame:
    teams = pd.read_csv(DATA_DIR / "Teams.csv")

    return teams
