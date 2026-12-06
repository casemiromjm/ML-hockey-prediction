"""
Load the data for predicting the penalty minutes (PIM) of every player.

Seasons in data/ have the real statistics. The test season released by the lecturers
(data/hockey_test_season/) only has the rosters, the team structure and the profile of new players.
"""

import pandas as pd

import hockey.constants as CONST
from hockey.shared import append_test_season, load_nhl_teams, load_supporting_tables

def load(test_year: int = CONST.TEST_YEAR) -> dict[str, pd.DataFrame]:
    """
    Returns:
        players: one row per player and season with the real statistics (stints summed)
        roster:  players, team and position of test_year (what is known the day before the season)
        master:  player profiles (height, weight, birth year)
        teams:   NHL teams per season (franchise, penalty minutes)
    """
    teams = load_nhl_teams(min_year=0)
    supporting_tables = load_supporting_tables(
        min_year=0,
        stats=["Scoring"],
        include_master=True,
    )
    players = _aggregate_player_seasons(supporting_tables["scoring"])

    teams, supporting_tables = append_test_season(teams, supporting_tables, test_year)
    scoring = supporting_tables["scoring"]

    if test_year in set(players["year"]):
        roster = players.loc[players["year"] == test_year, ["playerID", "year", "tmID", "pos"]]
    else:
        roster = scoring.loc[
            scoring["year"] == test_year, ["playerID", "year", "tmID", "pos"]
        ].copy()
        roster["pos"] = roster["pos"].str[0]

    return {
        "players": players,
        "roster": roster,
        "master": supporting_tables["master"],
        "teams": teams,
    }


def _aggregate_player_seasons(scoring: pd.DataFrame) -> pd.DataFrame:
    """Sum the stints of each player in each NHL season (a traded player has one row per team)."""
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
