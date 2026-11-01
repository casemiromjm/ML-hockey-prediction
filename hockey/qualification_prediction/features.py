import pandas as pd

def add_features(nhl: pd.DataFrame) -> pd.DataFrame:
    df = _add_team_lag_features(nhl)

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
