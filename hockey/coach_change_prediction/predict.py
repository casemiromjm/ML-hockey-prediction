import pandas as pd
from sklearn.metrics import f1_score, fbeta_score, recall_score, precision_score, average_precision_score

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
    pr_auc = average_precision_score(y_true, df[prob_col]) if prob_col is not None else None
    flagged = int(y_pred.sum())

    return {
        "f2": f2,
        "recall": recall,
        "precision": precision,
        "f1": f1,
        "pr_auc": pr_auc,
        "flagged": flagged
    }

def predict_season(df, test_year=CONST.TEST_YEAR, threshold=0.5):
    pass

def display_results(test: pd.DataFrame) -> None:
    pass
