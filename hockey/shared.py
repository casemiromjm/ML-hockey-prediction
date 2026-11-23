"""
Shared functions to all tasks
"""

import pandas as pd

import hockey.constants as CONSTANTS

def load_nhl_teams(min_year: int = 1990) -> pd.DataFrame:
    """
    Load NHL teams from min_year onwards
    """

    df = pd.read_csv(CONSTANTS.DATA_DIR / "Teams.csv")
    all_nhl: pd.DataFrame = df[(df["lgID"] == CONSTANTS.LEAGUE)]

    seasons = sorted(all_nhl["year"].unique())
    prev_season_map = {
        seasons[i]: seasons[i-1] for i in range(1, len(seasons))
    }

    # filter by min year
    nhl: pd.DataFrame = all_nhl[(all_nhl["year"] >= min_year)].copy()
    nhl["prev_year"] = nhl["year"].map(prev_season_map)

    return nhl

def load_supporting_tables(min_year: int, stats: list[str], include_master: bool = False,) -> dict[str, pd.DataFrame]:
    tables: dict[str, pd.DataFrame] = {}

    for stat in stats:
        df = pd.read_csv(CONSTANTS.DATA_DIR / f"{stat}.csv", low_memory=False)
        tables[stat.lower()] = df [
            (df["lgID"] == CONSTANTS.LEAGUE) & (df["year"] >= min_year)
        ].copy()

    if include_master:
        # useful for seeing if the roster has a lot of rookies or not. also good for checking the roster age
        tables["master"] = pd.read_csv(
            CONSTANTS.DATA_DIR / "Master.csv", low_memory=False
        )

    return tables

def add_standing_metrics(nhl: pd.DataFrame) -> pd.DataFrame:
    """Compute per-season standings metrics: pts_pct, goal_diff, qualified, div_rank, conf_rank"""
    df = nhl.copy()

    df["pts_pct"] = df["Pts"] / (2 * df["G"])
    df["goal_diff"] = df["GF"] - df["GA"]
    df["qualified"] = df["playoff"].notna()

    df["div_rank"] = df["rank"]

    df = df.sort_values(
        ["year", "confID", "Pts", "W", "goal_diff"],
        # oldest entry first, then have the "standings" itself
        ascending=[True, True, False, False, False]
    ).reset_index(drop=True)
    # standings for each conference
    df["conf_rank"] = df.groupby(["year", "confID"]).cumcount() + 1

    return df

def add_base_coach_features(nhl: pd.DataFrame, coaches: pd.DataFrame) -> pd.DataFrame:
    df = _add_opening_coach(nhl, coaches)
    df = _add_coach_prev_stats(df, coaches)
    df = _add_is_new_coach(df, coaches)

    return df

def _add_opening_coach(nhl: pd.DataFrame, coaches: pd.DataFrame) -> pd.DataFrame:
    opening_coaches = (
        coaches[coaches["stint"] == 1][["year", "tmID", "coachID"]]
        # handle detroit case: 2 coaches at the same time
        .drop_duplicates(subset=["year", "tmID"], keep="first")
    )

    df = nhl.merge(opening_coaches, on=["year", "tmID"], how="left")

    return df

def _add_coach_prev_stats(nhl: pd.DataFrame, coaches: pd.DataFrame) -> pd.DataFrame:
    coach_stats = (
        coaches.groupby(["coachID", "year"], as_index=False)
        .agg(
            prev_g=("g", "sum"),
            prev_w=("w", "sum"),
        )
        .rename(columns={"year": "prev_year"})
    )
    coach_stats["coach_prev_win_pct"] = coach_stats["prev_w"] / coach_stats["prev_g"].replace(0, pd.NA)

    df = nhl.merge(coach_stats[["coachID", "prev_year", "prev_g", "coach_prev_win_pct"]], on=["coachID", "prev_year"], how="left")
    df["is_rookie_coach"] = df["prev_g"].isna().astype(int)

    return df.drop(columns=["prev_g"])

def _add_is_new_coach(nhl: pd.DataFrame, coaches: pd.DataFrame) -> pd.DataFrame:
    # compute the last coaches of the season
    last_coaches = (
        coaches.sort_values("stint")
        .groupby(["year", "tmID"], as_index=False)["coachID"]
        .last()
        .merge(nhl[["year", "tmID", "franchID"]].drop_duplicates(), on=["year", "tmID"], how="inner")
        [["franchID", "year", "coachID"]]
        .rename(columns={"year": "prev_year", "coachID": "prev_coachID"})
    )

    df = nhl.merge(last_coaches, on=["franchID", "prev_year"], how="left")
    df["is_new_coach"] = (df["coachID"] != df["prev_coachID"]).astype(int)

    return df.drop(columns=["prev_coachID"])
