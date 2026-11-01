"""
Load datasets for predicting the regular season qualification
"""

import pandas as pd

import hockey.constants as CONSTANTS

def load_nhl_teams(min_year: int = 1990) -> pd.DataFrame:
    """
    Load NHL teams from min_year onwards and compute targets:
        - pts_pct: Points percentage Pts / (2 * G)
        - conf_rank: True conference rank (1..N) sorted by Pts, W, goal_diff
        - div_rank: True division rank
        - qualified: Boolean (True if team made playoffs)
        - prev_year: Previous available NHL season (handles 2004 lockout by 2005 pointing to 2003 directly)
    """
    df = pd.read_csv(CONSTANTS.DATA_DIR / "Teams.csv")
    all_nhl: pd.DataFrame = df[(df["lgID"] == CONSTANTS.LEAGUE)]

    seasons = sorted(all_nhl["year"].unique())
    prev_season_map = {
        seasons[i]: seasons[i-1] for i in range(1, len(seasons))
    }

    nhl: pd.DataFrame = all_nhl[(all_nhl["year"] >= min_year)].copy()

    nhl["pts_pct"] = nhl["Pts"] / (2 * nhl["G"])
    nhl["goal_diff"] = nhl["GF"] - nhl["GA"]
    nhl["qualified"] = nhl["playoff"].notna()

    nhl["div_rank"] = nhl["rank"]

    nhl = nhl.sort_values(
        ["year", "confID", "Pts", "W", "goal_diff"],
        # oldest entry first, then have the "standings" itself
        ascending=[True, True, False, False, False]
    ).reset_index(drop=True)
    # standings for each conference
    nhl["conf_rank"] = nhl.groupby(["year", "confID"]).cumcount() + 1

    nhl["prev_year"] = nhl["year"].map(prev_season_map)

    return nhl

def load_supporting_tables(min_year: int = 1990) -> dict[str, pd.DataFrame]:
    tables: dict[str, pd.DataFrame] = {}

    for stat in ["Scoring", "Goalies", "Coaches", "TeamsPost"]:
        df = pd.read_csv(CONSTANTS.DATA_DIR / f"{stat}.csv", low_memory=False)
        tables[stat.lower()] = df [
            (df["lgID"] == CONSTANTS.LEAGUE) & (df["year"] >= min_year)
        ].copy()

    # useful for seeing if the roster has a lot of rookies or not. also good for checking the roster age
    tables["master"] = pd.read_csv(CONSTANTS.DATA_DIR / "Master.csv", low_memory=False)

    return tables
