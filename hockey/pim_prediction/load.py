"""
Load the data for predicting the penalty minutes (PIM) of every player.

Seasons in data/ have the real statistics. The test season released by the lecturers
(hockey_test_season/) only has the rosters, the team structure and the profile of new players.
"""

import pandas as pd

import hockey.constants as CONST


def load(test_year: int) -> dict[str, pd.DataFrame]:
    """
    Returns:
        players: one row per player and season with the real statistics (stints summed)
        roster:  players, team and position of test_year (what is known the day before the season)
        master:  player profiles (height, weight, birth year)
        teams:   NHL teams per season (franchise, penalty minutes)
    """
    players = load_player_seasons()
    master = pd.read_csv(CONST.DATA_DIR / "Master.csv", low_memory=False)
    teams = pd.read_csv(CONST.DATA_DIR / "Teams.csv")
    teams = teams[teams["lgID"] == CONST.LEAGUE]

    if test_year in set(players["year"]):
        roster = players.loc[players["year"] == test_year, ["playerID", "year", "tmID", "pos"]]
    else:
        roster, master, teams = _load_test_season(test_year, master, teams)

    return {"players": players, "roster": roster, "master": master, "teams": teams}


def load_player_seasons() -> pd.DataFrame:
    """Sum the stints of each player in each NHL season (a traded player has one row per team)."""
    scoring = pd.read_csv(CONST.DATA_DIR / "Scoring.csv", low_memory=False)
    scoring = scoring[scoring["lgID"] == CONST.LEAGUE]

    players = (
        scoring.sort_values("stint")
        .groupby(["playerID", "year"], as_index=False)
        .agg(
            tmID=("tmID", "first"),
            pos=("pos", "first"),
            GP=("GP", "sum"),
            G=("G", "sum"),
            A=("A", "sum"),
            Pts=("Pts", "sum"),
            PIM=("PIM", "sum"),
            plus_minus=("+/-", "sum"),
        )
    )
    # mixed positions such as "R/D" -> "R"
    players["pos"] = players["pos"].str[0]

    return players


def _load_test_season(test_year: int, master: pd.DataFrame, teams: pd.DataFrame):
    scoring_path = CONST.TEST_SEASON_DIR / "Scoring.csv"
    if not scoring_path.exists():
        raise FileNotFoundError(f"No data for season {test_year} in data/ nor in {CONST.TEST_SEASON_DIR}")

    roster = pd.read_csv(scoring_path)
    roster = roster[(roster["lgID"] == CONST.LEAGUE) & (roster["year"] == test_year)]
    if roster.empty:
        raise ValueError(f"The test season in {CONST.TEST_SEASON_DIR} is not {test_year}")
    roster = roster[["playerID", "year", "tmID", "pos"]].copy()
    roster["pos"] = roster["pos"].str[0]

    # new players and the structure of the test season
    new_master = pd.read_csv(CONST.TEST_SEASON_DIR / "Master.csv", low_memory=False)
    master = pd.concat([master, new_master], ignore_index=True)
    # keep the latest profile of each player (rows without playerID are coaches only)
    master = master[master["playerID"].isna() | ~master["playerID"].duplicated(keep="last")]
    new_teams = pd.read_csv(CONST.TEST_SEASON_DIR / "Teams.csv")
    teams = pd.concat([teams, new_teams[new_teams["lgID"] == CONST.LEAGUE]], ignore_index=True)

    return roster, master, teams
