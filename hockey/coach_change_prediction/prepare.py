import pandas as pd

from hockey.shared import add_standing_metrics, add_base_coach_features

def add_targets(nhl: pd.DataFrame, coaches: pd.DataFrame) -> pd.DataFrame:
    df = add_standing_metrics(nhl)

    changes = coaches.groupby(["year", "tmID"], as_index=False)["stint"].max()
    changes["changed_coach"] = (changes["stint"] > 1).astype(int)
    changes = changes[["year", "tmID", "changed_coach"]]

    df = df.merge(changes, on=["year", "tmID"], how="left")
    # Unplayed test seasons only have opening-day coaches (stint=1), so target is unknown
    df.loc[df["Pts"].isna(), "changed_coach"] = float("nan")
    return df


def add_features(nhl: pd.DataFrame, supporting_tables, start_year):
    df = _add_team_lag_features(nhl)
    df = _add_coach_features(df, supporting_tables["coaches"], supporting_tables["awardscoaches"])

    df = df[df["year"] >= start_year].reset_index(drop=True)

    return df

def _add_team_lag_features(nhl: pd.DataFrame):
    df = nhl.copy()

    # team featuress
    df["goal_diff_per_g"] = df["goal_diff"] / df["G"]
    # pythagorean expectation:  estimates a team's win/point pct should have been based purely on goals scored and goals allowed. good for "measuring" luck
    df["pythag_pct"] = (df["GF"] ** 2) / (df["GF"] ** 2 + df["GA"] ** 2)
    # power play efficiency
    df["pp_pct"] = df["PPG"] / df["PPC"]
    # penalty kill efficiency
    df["pk_pct"] = 1.0 - (df["PKG"] / df["PKC"])
    df["conf_size"] = df.groupby(["year", "confID"])["tmID"].transform("count")
    df["conf_rank_pct"] = df["conf_rank"] / df["conf_size"]

    # just a sanity check to avoid leaking data of the current season. we only need data from the previous season
    tmp_features = ["goal_diff_per_g", "pythag_pct", "pp_pct", "pk_pct", "conf_size", "conf_rank_pct"]

    lag_cols = [
        "pts_pct",
        "conf_rank",
        "qualified",
        "goal_diff_per_g",
        "pythag_pct",
        "pp_pct",
        "pk_pct",
        "conf_size",
        "conf_rank_pct",
        "changed_coach"
    ]
    prev_stats = df[["franchID", "year"] + lag_cols].rename(
        columns={"year": "prev_year", **{c: f"prev_{c}" for c in lag_cols}}
    )

    merged = df.drop(columns=tmp_features).merge(prev_stats, on=["franchID", "prev_year"], how="left")

    merged["prev_qualified"] = merged["prev_qualified"].astype(float)
    merged["is_expansion"] = merged["prev_pts_pct"].isna().astype(int)
    merged["prev_luck"] = merged["prev_pts_pct"] - merged["prev_pythag_pct"]

    return merged

def _add_coach_features(nhl: pd.DataFrame, coaches: pd.DataFrame, awards_coaches: pd.DataFrame):
    df = add_base_coach_features(nhl, coaches)
    df = _add_coach_tenure(df)
    df = _add_coach_career_win_pct(df, coaches)
    df = _add_coach_awards(df, awards_coaches)

    return df

def _add_coach_tenure(nhl_coach: pd.DataFrame):
    df = nhl_coach.sort_values(["franchID", "year"]).copy()

    prev_coach = df.groupby("franchID")["coachID"].shift(1)

    is_new_streak = df["coachID"] != prev_coach
    streak_id = is_new_streak.cumsum()

    df["coach_tenure"] = df.groupby(["franchID", streak_id]).cumcount()

    return df

def _add_coach_career_win_pct(nhl_coach: pd.DataFrame, coaches: pd.DataFrame):
    career = (
        coaches.groupby(["coachID", "year"], as_index=False)
        .agg(g=("g", "sum"), w=("w", "sum"))
        .sort_values(["coachID", "year"])
    )

    career["career_g"] = career.groupby(["coachID"])["g"].cumsum() - career["g"]
    career["career_w"] = career.groupby(["coachID"])["w"].cumsum() - career["w"]

    career["coach_career_win_pct"] = (
        career["career_w"] / career["career_g"].astype(float)
    )

    return nhl_coach.merge(career[["coachID", "year", "coach_career_win_pct"]], on=["coachID", "year"], how="left")

def _add_coach_awards(nhl_coach: pd.DataFrame, awards_coaches: pd.DataFrame):
    df = awards_coaches[awards_coaches["award"] == "Jack Adams"]

    awarded = (
        df.groupby("coachID", as_index=False)
        ["year"].min()
        .rename(columns={"year": "first_awarded_year"})
    )

    df = nhl_coach.merge(awarded, on="coachID", how="left")
    df["coach_prev_jack_adams"] = (df["first_awarded_year"] < df["year"]).astype(int)

    df = df.drop(columns=["first_awarded_year"])
    return df
