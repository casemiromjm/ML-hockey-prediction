"""
Features for predicting the penalty minutes (PIM) of every player.
Only information available the day before the season is used: the roster (team and position),
the player's NHL history up to the previous season and his profile.
Chosen in notebooks/05_pim_modeling.ipynb (section 0.2).
"""

import numpy as np
import pandas as pd

import hockey.constants as CONST


def build_dataset(data: dict[str, pd.DataFrame], test_year: int, start_year: int = CONST.PIM_START_YEAR) -> pd.DataFrame:
    """
    One row per player and season, from start_year to test_year, with the features and the target (PIM).
    The target of test_year is NaN when the season has not been played (e.g. the 2010 test season).
    """
    players, teams = data["players"], data["teams"]

    past_roster = players.loc[
        (players["year"] >= start_year) & (players["year"] < test_year), ["playerID", "year", "tmID", "pos"]
    ]
    roster = pd.concat([past_roster, data["roster"]], ignore_index=True)

    df = add_features(roster, players, data["master"], teams)
    return add_targets(df, players)


def add_targets(df: pd.DataFrame, players: pd.DataFrame) -> pd.DataFrame:
    return df.merge(players[["playerID", "year", "PIM"]], on=["playerID", "year"], how="left")


def add_features(roster: pd.DataFrame, players: pd.DataFrame, master: pd.DataFrame, teams: pd.DataFrame) -> pd.DataFrame:
    prev_season = _previous_season_map(teams)

    df = roster[["playerID", "year", "tmID", "pos"]].copy()
    df["prev_year"] = df["year"].map(prev_season)
    df["prev2_year"] = df["prev_year"].map(prev_season)

    df = _add_history(df, players)
    df = _add_profile(df, master)
    df = _add_context(df, players, teams)

    return df.drop(columns=["prev2_year"])


def _previous_season_map(teams: pd.DataFrame) -> dict[int, int]:
    """Previous *existing* season (2004 did not happen: lockout)."""
    seasons = sorted(teams["year"].unique())
    prev = {seasons[i]: seasons[i - 1] for i in range(1, len(seasons))}
    prev[seasons[-1] + 1] = seasons[-1]
    return prev


def _add_history(df: pd.DataFrame, players: pd.DataFrame) -> pd.DataFrame:
    stats = players[["playerID", "year", "tmID", "GP", "PIM", "Pts", "plus_minus"]]

    # last season and the one before
    prev = stats.rename(columns={
        "year": "prev_year", "tmID": "prev_tmID", "GP": "prev_GP", "PIM": "prev_PIM",
        "Pts": "prev_Pts", "plus_minus": "prev_plus_minus",
    })
    df = df.merge(prev, on=["playerID", "prev_year"], how="left")
    prev2 = stats[["playerID", "year", "PIM"]].rename(columns={"year": "prev2_year", "PIM": "prev2_PIM"})
    df = df.merge(prev2, on=["playerID", "prev2_year"], how="left")

    df["prev_PIM_per_gp"] = df["prev_PIM"] / df["prev_GP"].replace(0, np.nan)
    df["prev_Pts_per_gp"] = df["prev_Pts"] / df["prev_GP"].replace(0, np.nan)

    # career up to (and including) the previous season
    hist = df[["playerID", "year"]].drop_duplicates().merge(
        stats[["playerID", "year", "GP", "PIM"]].rename(columns={"year": "past_year"}), on="playerID"
    )
    hist = hist[hist["past_year"] < hist["year"]]
    career = hist.groupby(["playerID", "year"], as_index=False).agg(
        career_GP=("GP", "sum"), career_PIM=("PIM", "sum"), n_seasons=("past_year", "nunique")
    )
    df = df.merge(career, on=["playerID", "year"], how="left")
    df["n_seasons"] = df["n_seasons"].fillna(0)
    df["career_GP"] = df["career_GP"].fillna(0)
    df["career_PIM_per_gp"] = df["career_PIM"] / df["career_GP"].replace(0, np.nan)

    df["is_rookie"] = (df["n_seasons"] == 0).astype(int)
    df["played_prev_season"] = df["prev_GP"].notna().astype(int)
    df["changed_team"] = (df["prev_tmID"].notna() & (df["prev_tmID"] != df["tmID"])).astype(int)

    return df.drop(columns=["prev_tmID", "prev_Pts", "career_PIM"])


def _add_profile(df: pd.DataFrame, master: pd.DataFrame) -> pd.DataFrame:
    prof = (
        master[["playerID", "firstName", "lastName", "birthYear", "height", "weight"]]
        .dropna(subset=["playerID"])
        .drop_duplicates("playerID", keep="last")
    )
    df = df.merge(prof, on="playerID", how="left")
    df["playerName"] = (
        df["firstName"].fillna("") + " " + df["lastName"].fillna("")
    ).str.strip()
    df["age"] = df["year"] - df["birthYear"]
    for pos in ["C", "L", "R", "D"]:
        df[f"pos_{pos}"] = (df["pos"] == pos).astype(int)

    return df.drop(columns=["firstName", "lastName", "birthYear"])


def _add_context(df: pd.DataFrame, players: pd.DataFrame, teams: pd.DataFrame) -> pd.DataFrame:
    # the new team's penalty minutes per game last season (followed through franchID)
    team_rate = teams.assign(team_PIM_per_g=teams["PIM"] / teams["G"])
    df = df.merge(teams[["year", "tmID", "franchID"]], on=["year", "tmID"], how="left")
    df = df.merge(
        team_rate[["franchID", "year", "team_PIM_per_g"]].rename(
            columns={"year": "prev_year", "team_PIM_per_g": "team_prev_PIM_per_g"}
        ),
        on=["franchID", "prev_year"],
        how="left",
    )

    # league-wide penalty rate last season (PIM fell over time)
    totals = players.groupby("year")[["PIM", "GP"]].sum()
    df["league_prev_PIM_per_gp"] = df["prev_year"].map(totals["PIM"] / totals["GP"])

    return df.drop(columns=["franchID"])
