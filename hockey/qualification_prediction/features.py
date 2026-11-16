import pandas as pd

from hockey.shared import load_nhl_teams

def add_targets(nhl: pd.DataFrame):
    """Compute Task (a) targets: pts_pct, conf_rank, div_rank, qualified."""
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

def add_features(nhl: pd.DataFrame,supporting_tables: dict[str, pd.DataFrame], start_year: int = 1991) -> pd.DataFrame:
    df = _add_team_lag_features(nhl)
    df = _add_roster_features(df, supporting_tables)
    df = _add_coach_features(df, supporting_tables["coaches"])

    # TODO: cache feature engineering to be faster

    # filter to start_year (min_year in load + 1) to avoid having NaN features
    df = df[df["year"] >= start_year].reset_index(drop=True)

    return df

def _add_team_lag_features(nhl: pd.DataFrame) -> pd.DataFrame:
    df = nhl.copy()

    df["goal_diff_per_g"] = df["goal_diff"] / df["G"]
    # pythagorean expectation:  estimates a team's win/point pct should have been based purely on goals scored and goals allowed. good for "measuring" luck
    df["pythag_pct"] = (df["GF"] ** 2) / (df["GF"] ** 2 + df["GA"] ** 2)
    # power play efficiency
    df["pp_pct"] = df["PPG"] / df["PPC"]
    # penalty kill efficiency
    df["pk_pct"] = 1.0 - (df["PKG"] / df["PKC"])

    # just a sanity check to avoid leaking data of the current season. we only need data from the previous season
    tmp_features = ["goal_diff_per_g", "pythag_pct", "pp_pct", "pk_pct"]

    lag_cols = [
        "pts_pct",
        "conf_rank",
        "qualified",
        "goal_diff_per_g",
        "pythag_pct",
        "pp_pct",
        "pk_pct",
    ]
    prev_stats = df[["franchID", "year"] + lag_cols].rename(
        columns={"year": "prev_year", **{c: f"prev_{c}" for c in lag_cols}}
    )

    merged = df.drop(columns=tmp_features).merge(prev_stats, on=["franchID", "prev_year"], how="left")

    merged["is_expansion"] = merged["prev_pts_pct"].isna().astype(int)
    merged["prev_luck"] = merged["prev_pts_pct"] - merged["prev_pythag_pct"]

    return merged

def _add_roster_features(nhl: pd.DataFrame, supporting_tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Add the following features:
        - roster_prev_pts: Total points scored in t - 1 by the players on season t's opening roster
        - roster_prev_goals: Total goals scored in t - 1 by the players on season t's opening roster
        - roster_top3_prev_pts: Combined t - 1 points of the roster's top 3 scorers (offensive star power)
        - roster_prev_plus_minus: Combined t - 1 + / - of the opening roster
        - roster_avg_age: Average age of the opening roster in season t
        - roster_rookie_pct: Share of opening-roster players who played 0 NHL games in t - 1
        - goalie_prev_sv_pct: Save percentage in t - 1 of the roster's #1 goalie (by minutes played)
    """
    df = nhl.copy()

    scoring = supporting_tables["scoring"]
    goalies = supporting_tables["goalies"]
    master = supporting_tables["master"]

    roster = (
        scoring[scoring["stint"] == 1][["year", "tmID", "playerID"]]
        .drop_duplicates()
        .merge(df[["year", "tmID", "prev_year"]], on=["year", "tmID"], how="inner")
    )

    prev_skater_stats = (
        scoring.groupby(["playerID", "year"], as_index=False)
        .agg(
            prev_gp=("GP", "sum"),
            prev_g=("G", "sum"),
            prev_pts=("Pts", "sum"),
            prev_pm=("+/-", "sum"),
        )
        .rename(columns={"year": "prev_year"})
    )

    roster = roster.merge(prev_skater_stats, on=["playerID", "prev_year"], how="left")
    roster = roster.merge(master[["playerID", "birthYear"]], on="playerID", how="left")

    roster["age"] = roster["year"] - roster["birthYear"]
    roster["is_rookie"] = roster["prev_gp"].isna().astype(int)
    roster[["prev_gp", "prev_g", "prev_pts", "prev_pm"]] = roster[["prev_gp", "prev_g", "prev_pts", "prev_pm"]].fillna(0)

    skater_team_feats = (
        roster.groupby(["year", "tmID"], as_index=False)
        .agg(
            roster_prev_pts=("prev_pts", "sum"),
            roster_prev_goals=("prev_g", "sum"),
            # Star power: combined points of the top 3 scorers from prev_year
            roster_top3_prev_pts=("prev_pts", lambda s: s.nlargest(3).sum()),
            roster_prev_plus_minus=("prev_pm", "sum"),
            roster_avg_age=("age", "mean"),
            roster_rookie_pct=("is_rookie", "mean"),
        )
    )

    goalie_roster = (
        goalies[goalies["stint"] == 1][["year", "tmID", "playerID"]]
        .drop_duplicates()
        .merge(df[["year", "tmID", "prev_year"]], on=["year", "tmID"], how="inner")
    )

    prev_goalie_stats = (
        goalies.groupby(["playerID", "year"], as_index=False)
        .agg(
            prev_min=("Min", "sum"),
            prev_ga=("GA", "sum"),
            prev_sa=("SA", "sum"),
        )
        .rename(columns={"year": "prev_year"})
    )
    prev_goalie_stats["prev_sv_pct"] = 1.0 - (prev_goalie_stats["prev_ga"] / prev_goalie_stats["prev_sa"].replace(0, pd.NA))

    goalie_roster = goalie_roster.merge(
        prev_goalie_stats, on=["playerID", "prev_year"], how="left"
    )

    primary_goalie = (
        goalie_roster.sort_values("prev_min", ascending=False)
        .groupby(["year", "tmID"], as_index=False)
        .first()[["year", "tmID", "prev_sv_pct"]]
        .rename(columns={"prev_sv_pct": "goalie_prev_sv_pct"})
    )

    df = df.merge(skater_team_feats, on=["year", "tmID"], how="left")
    df = df.merge(primary_goalie, on=["year", "tmID"], how="left")

    return df

def _add_coach_features(nhl: pd.DataFrame, coaches: pd.DataFrame) -> pd.DataFrame:
    df = nhl.copy()

    opening_coaches = (
        coaches[coaches["stint"] == 1][["year", "tmID", "coachID"]]
        # handle detroit case: 2 coaches at the same time
        .drop_duplicates(subset=["year", "tmID"], keep="first")
        .merge(df[["year", "tmID", "franchID", "prev_year"]], on=["year", "tmID"], how="inner")
    )

    coach_stats = (
        coaches.groupby(["coachID", "year"], as_index=False)
        .agg(
            prev_g=("g", "sum"),
            prev_w=("w", "sum"),
        )
        .rename(columns={"year": "prev_year"})
    )
    coach_stats["coach_prev_win_pct"] = coach_stats["prev_w"] / coach_stats["prev_g"].replace(0, pd.NA)

    opening_coaches = opening_coaches.merge(coach_stats, on=["coachID", "prev_year"], how="left")
    opening_coaches["is_rookie_coach"] = opening_coaches["prev_g"].isna().astype(int)

    last_coaches = (
        coaches.sort_values("stint")
        .groupby(["year", "tmID"], as_index=False)["coachID"]
        .last()
        .merge(df[["year", "tmID", "franchID"]].drop_duplicates(), on=["year", "tmID"], how="inner")[["franchID", "year", "coachID"]]
        .rename(columns={"year": "prev_year", "coachID": "prev_coachID"})
    )

    opening_coaches = opening_coaches.merge(last_coaches, on=["franchID", "prev_year"], how="left")
    opening_coaches["is_new_coach"] = (opening_coaches["coachID"] != opening_coaches["prev_coachID"]).astype(int)

    # usefult for skipping tmp cols
    coach_cols = ["year", "tmID", "coach_prev_win_pct", "is_new_coach", "is_rookie_coach"]
    df = df.merge(opening_coaches[coach_cols], on=["year", "tmID"], how="left")

    return df
