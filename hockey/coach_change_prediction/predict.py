import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, fbeta_score, recall_score, precision_score, average_precision_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import hockey.constants as CONST

FEATURE_COLS = [
    # team performance features
    "prev_pts_pct",
    "prev_conf_rank",
    "prev_conf_rank_pct",
    "prev_qualified",
    "prev_goal_diff_per_g",
    "prev_pythag_pct",
    "prev_pp_pct",
    "prev_pk_pct",
    "prev_luck",
    "prev_changed_coach",
    "is_expansion",
    # coach history features
    "coach_prev_win_pct",
    "is_rookie_coach",
    "is_new_coach",
    "coach_tenure",
    "coach_career_win_pct",
    "coach_prev_jack_adams",
]

def _evaluate(df: pd.DataFrame, pred_col: str, prob_col: str | None = None, true_col: str = "changed_coach"):
    y_true = df[true_col]
    y_pred = df[pred_col]

    f2 = fbeta_score(y_true, y_pred, beta=2, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    precision = precision_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    pr_auc = average_precision_score(y_true, df[prob_col].fillna(0)) if prob_col is not None else None
    flagged = int(y_pred.sum())

    return {
        "f2": f2,
        "recall": recall,
        "precision": precision,
        "f1": f1,
        "pr_auc": pr_auc,
        "flagged": flagged
    }

# chosen in notebooks/02_coach_change_modeling.ipynb (step 4)
LOGREG_C = 0.01
TOP_K = 6  # teams flagged per season (same as the baseline: 3 worst per conference)

def _flag_top_k(df: pd.DataFrame, prob_col: str, k: int = TOP_K) -> pd.Series:
    rank = df.groupby("year")[prob_col].rank(ascending=False, method="first")
    return (rank <= k).astype(int)

def _baseline_predict(df: pd.DataFrame, k: int = 3) -> pd.Series:
    # the k worst teams of each conference last season change coach
    return (df["prev_conf_rank"] > df["prev_conf_size"] - k).astype(int)

def predict_season(df: pd.DataFrame, test_year: int = CONST.TEST_YEAR, k: int = TOP_K) -> pd.DataFrame:
    """
    Train a logistic regression on all seasons before test_year,
    estimate each team's risk of changing coach in test_year and flag the k riskiest teams.
    Also computes the baseline for benchmark.
    """
    train = df[(df["year"] < test_year) & df["changed_coach"].notna()].copy()
    test = df[df["year"] == test_year].copy()

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(C=LOGREG_C, class_weight="balanced", max_iter=1000)),
    ])
    model.fit(train[FEATURE_COLS], train["changed_coach"])

    test["prob_change"] = model.predict_proba(test[FEATURE_COLS])[:, 1]
    test["pred_change"] = _flag_top_k(test, "prob_change", k)
    test["pred_baseline"] = _baseline_predict(test)

    return test

def display_results(test: pd.DataFrame) -> None:
    """Print the benchmark comparison (when real results exist) and the teams sorted by predicted risk."""
    year = int(test["year"].iloc[0])
    known = bool(test["changed_coach"].notna().all())

    if known:
        _print_benchmark(test, year)
    else:
        print(f"\nSeason {year} has not been played: no real coaching changes to compare with.")

    _print_risk_ranking(test, year)


def _print_benchmark(test: pd.DataFrame, year: int) -> None:
    model_metrics = _evaluate(test, "pred_change", "prob_change")
    baseline_metrics = _evaluate(test, "pred_baseline", "prev_conf_rank_pct")
    real_changes = int(test["changed_coach"].sum())

    print("\n" + "=" * 50)
    print(f"  COACH CHANGE BENCHMARK (Season {year})")
    print("=" * 50)
    print(f"{'Metric':<20} | {'Baseline':<10} | {'Model':<10}")
    print("-" * 50)
    for key, label in [
        ("f2", "F2"),
        ("recall", "RECALL"),
        ("precision", "PRECISION"),
        ("pr_auc", "PR-AUC"),
    ]:
        print(f"{label:<20} | {baseline_metrics[key]:<10.3f} | {model_metrics[key]:<10.3f}")
    print(f"{'Teams flagged':<20} | {baseline_metrics['flagged']:<10} | {model_metrics['flagged']:<10}")
    print(f"{'Real changes':<20} | {real_changes:<10} | {real_changes:<10}")
    print("=" * 50)


def _print_risk_ranking(test: pd.DataFrame, year: int) -> None:
    print(f"\n--- Teams by predicted risk (Season {year}) ---")
    header = f"{'Rank':<5} {'Team':<6} {'Conf':<5} {'Risk':<7} {'Model':<7} {'Baseline':<9} {'Real':<8}"
    print(header)
    print("-" * len(header))

    ranked = test.sort_values("prob_change", ascending=False).reset_index(drop=True)
    for i, r in ranked.iterrows():
        model_str = "CHANGE" if r["pred_change"] else "-"
        base_str = "CHANGE" if r["pred_baseline"] else "-"
        real_str = "?" if pd.isna(r["changed_coach"]) else ("CHANGED" if r["changed_coach"] else "-")
        print(
            f"{i + 1:<5} {r['tmID']:<6} {r['confID']:<5} {r['prob_change']:<7.0%} "
            f"{model_str:<7} {base_str:<9} {real_str:<8}"
        )
