import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import hockey.constants as CONST

FEATURES = [
    # last season
    "prev_PIM",
    "prev_GP",
    "prev_PIM_per_gp",
    "prev_Pts_per_gp",
    "prev_plus_minus",
    # earlier history
    "prev2_PIM",
    "career_GP",
    "career_PIM_per_gp",
    "n_seasons",
    # profile
    "pos_C",
    "pos_L",
    "pos_R",
    "pos_D",
    "age",
    "height",
    "weight",
    # context
    "is_rookie",
    "played_prev_season",
    "changed_team",
    "team_prev_PIM_per_g",
    "league_prev_PIM_per_gp",
]

# chosen in notebooks/05_pim_modeling.ipynb (section 4): absolute-error loss = the metric we evaluate (MAE).
# Early stopping is off so the model always uses the 100 iterations checked in section 7 (and is reproducible).
GBOOST_PARAMS = {"loss": "absolute_error", "learning_rate": 0.1, "max_leaf_nodes": 15, "max_iter": 100, "early_stopping": False}

def make_model() -> Pipeline:
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("model", HistGradientBoostingRegressor(random_state=42, **GBOOST_PARAMS)),
    ])

def _evaluate(y_true, y_pred) -> dict[str, float]:
    return {
        "MAE": mean_absolute_error(y_true, y_pred),
        "RMSE": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        "Spearman": spearmanr(y_true, y_pred).statistic if np.std(y_pred) > 0 else np.nan,
    }

def predict_season(df: pd.DataFrame, test_year: int = CONST.TEST_YEAR) -> pd.DataFrame:
    """
    Train on all seasons before test_year and predict the PIM of every player of test_year.
    Skaters: gradient boosting. Goalies: median PIM of the goalies in the training seasons.
    Also computes the baseline ("each player repeats last season's PIM") for benchmark.
    """
    past = df[(df["year"] < test_year) & df["PIM"].notna()]
    target = df[df["year"] == test_year].copy()
    if target.empty:
        raise ValueError(f"No players for season {test_year}")

    past_skaters, past_goalies = past[past["pos"] != "G"], past[past["pos"] == "G"]
    skater_median, goalie_median = past_skaters["PIM"].median(), past_goalies["PIM"].median()

    model = make_model().fit(past_skaters[FEATURES], past_skaters["PIM"])

    is_goalie = target["pos"] == "G"
    target["pred_PIM"] = goalie_median
    # Penalty minutes cannot be negative
    target.loc[~is_goalie, "pred_PIM"] = np.clip(
        model.predict(target.loc[~is_goalie, FEATURES]), 0, None
    )

    target["pred_baseline"] = target["prev_PIM"].fillna(skater_median)
    target.loc[is_goalie, "pred_baseline"] = target.loc[is_goalie, "prev_PIM"].fillna(goalie_median)

    return target

def display_results(test: pd.DataFrame, top: int = 20) -> None:
    """Print the benchmark (when the real PIM is known) and the players with the most predicted PIM."""
    year = int(test["year"].iloc[0])
    known = bool(test["PIM"].notna().all())

    if known:
        _print_benchmark(test, year)
    else:
        print(f"\nSeason {year} has not been played: no real PIM to compare with.")

    _print_summary(test)
    _print_top_players(test, year, top)

def _print_benchmark(test: pd.DataFrame, year: int) -> None:
    skaters = test[test["pos"] != "G"]
    rows = [
        ("Skaters", _evaluate(skaters["PIM"], skaters["pred_baseline"]), _evaluate(skaters["PIM"], skaters["pred_PIM"])),
        ("Whole roster", _evaluate(test["PIM"], test["pred_baseline"]), _evaluate(test["PIM"], test["pred_PIM"])),
    ]
    print("\n" + "=" * 58)
    print(f"  PENALTY MINUTES BENCHMARK (Season {year})")
    print("=" * 58)
    print(f"{'Players':<14} {'Metric':<10} | {'Baseline':<10} | {'Model':<10}")
    print("-" * 58)
    for group, base, model in rows:
        for metric in ["MAE", "RMSE", "Spearman"]:
            print(f"{group:<14} {metric:<10} | {base[metric]:<10.2f} | {model[metric]:<10.2f}")
    print("=" * 58)
    print("Baseline: each player repeats last season's PIM.")

def _print_summary(test: pd.DataFrame) -> None:
    single_team = test["tmID"].nunique() == 1
    pim_label = "predicted team PIM" if single_team else "predicted PIM per team"
    print(f"\n--- {len(test)} players | rookies: {int(test['is_rookie'].sum())} | "
          f"{pim_label}: {test.groupby('tmID')['pred_PIM'].sum().mean():.0f} ---")

def _print_top_players(test: pd.DataFrame, year: int, top: int) -> None:
    if test["tmID"].nunique() == 1 and top >= len(test):
        team = test["tmID"].iloc[0]
        print(f"\n--- All {len(test)} players starting with {team} by predicted PIM (Season {year}) ---")
    else:
        print(f"\n--- Top {top} players by predicted PIM (Season {year}) ---")
    header = f"{'Rank':<5} {'PlayerID':<12} {'Name':<22} {'Team':<5} {'Pos':<4} {'Last season':<12} {'Predicted':<10} {'Real':<6}"
    print(header)
    print("-" * len(header))
    ranked = test.sort_values("pred_PIM", ascending=False).head(top).reset_index(drop=True)
    for i, r in ranked.iterrows():
        name = r["playerName"] if pd.notna(r.get("playerName")) and r["playerName"] else "-"
        last = "rookie" if r["is_rookie"] else ("-" if pd.isna(r["prev_PIM"]) else f"{r['prev_PIM']:.0f}")
        real = "?" if pd.isna(r["PIM"]) else f"{r['PIM']:.0f}"
        print(f"{i + 1:<5} {r['playerID']:<12} {name:<22} {r['tmID']:<5} {r['pos']:<4} {last:<12} {r['pred_PIM']:<10.0f} {real:<6}")

def save_predictions(test: pd.DataFrame) -> str:
    """Save one row per player with the predicted PIM to data/predictions/pim_<year>.csv."""
    year = int(test["year"].iloc[0])
    CONST.PREDICTIONS_DIR.mkdir(parents=True, exist_ok=True)
    path = CONST.PREDICTIONS_DIR / f"pim_{year}.csv"

    out = test[["playerID", "playerName", "year", "tmID", "pos", "pred_PIM", "pred_baseline", "PIM"]].rename(
        columns={"pred_PIM": "predicted_PIM", "pred_baseline": "baseline_PIM", "PIM": "real_PIM"}
    )
    out["predicted_PIM"] = out["predicted_PIM"].round(1)
    out.sort_values(["tmID", "predicted_PIM"], ascending=[True, False]).to_csv(path, index=False)

    return str(path)
