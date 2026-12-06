import pandas as pd
from scipy.stats import spearmanr
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import hockey.constants as CONST

FEATURE_COLS = [
    # team historical performance
    "prev_pts_pct",
    "rolling3_pts_pct",
    "prev_conf_rank",
    "prev_goal_diff_per_g",
    "prev_pythag_pct",
    "prev_pp_pct",
    "prev_pk_pct",
    "prev_luck",
    "is_expansion",
    # roster stats
    "roster_prev_pts",
    "roster_prev_goals",
    "roster_top3_prev_pts",
    "roster_prev_plus_minus",
    "roster_avg_age",
    "roster_rookie_pct",
    "goalie_prev_sv_pct",
    # coaching staff info
    "coach_prev_win_pct",
    "is_new_coach",
    "is_rookie_coach",
]

def evaluate(
        df: pd.DataFrame,
        pred_rank_col: str,
        pred_qual_col: str,
        true_rank_col: str = "conf_rank",
        true_qual_col: str = "qualified",
    ) -> dict[str, float]:
        spearmans = []
        for _conf, grp in df.groupby("confID"):
            rho, _ = spearmanr(grp[true_rank_col], grp[pred_rank_col])
            spearmans.append(rho)

        avg_spearman = float(sum(spearmans) / len(spearmans)) if spearmans else 0.0
        mae = float((df[true_rank_col] - df[pred_rank_col]).abs().mean())
        playoff_acc = float((df[true_qual_col] == df[pred_qual_col]).mean())

        return {
            "spearman": avg_spearman,
            "mae": mae,
            "playoff_acc": playoff_acc
        }

def predict_season(
        df: pd.DataFrame, test_year: int = CONST.TEST_YEAR
    ) -> pd.DataFrame:
    """
    Train a Ridge regression model on seasons before test_year,
    predict test_year points percentage, and derive conference standings.
    Also computes the naive baseline (last season's finish) for benchmark.
    """
    train = df[df["year"] < test_year].copy()
    test = df[df["year"] == test_year].copy()

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("regressor", Ridge(alpha=CONST.RIDGE_ALPHA)),
    ])

    # use historical data to train
    model.fit(train[FEATURE_COLS], train["pts_pct"])

    # predict points percentage for test season
    test["pred_pts_pct"] = model.predict(test[FEATURE_COLS])

    # derive predicted conference ranks (1..15)
    test["pred_conf_rank"] = (
        test.groupby("confID")["pred_pts_pct"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    test = assign_playoff_seeds(test, pts_col="pred_pts_pct")

    # naive baseline: rank directly by previous season's points percentage; assume teams' standings does not change
    test["base_conf_rank"] = (
        test.groupby("confID")["prev_pts_pct"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    test["base_qualified"] = test["base_conf_rank"] <= CONST.PLAYOFF_SPOTS_PER_CONF

    return test

def display_results(test: pd.DataFrame) -> None:
    """Print benchmark comparison (when real results exist), overall standings, and conference breakdowns."""
    known = bool(test["pts_pct"].notna().all())
    if known:
        _print_benchmark(test)
    else:
        season = int(test["year"].iloc[0])
        print(f"\nSeason {season} has not been played: no real standings to compare with.")

    _print_overall_standings(test, known=known)
    _print_conference_standings(test, known=known)

def _format_rank_diff(diff_val: int) -> str:
    return f"{diff_val:>+2}" if diff_val != 0 else " ="

def _print_benchmark(test: pd.DataFrame) -> None:
    baseline_metrics = evaluate(test, "base_conf_rank", "base_qualified")
    model_metrics = evaluate(test, "pred_conf_rank", "pred_qualified")

    print("\n" + "=" * 62)
    print(f"  MODEL BENCHMARK RESULTS (Season {test['year'].iloc[0]})")
    print("=" * 62)
    print(f"{'Metric':<30} | {'Baseline':<12} | {'Model':<12}")
    print("-" * 62)
    print(
        f"{'Spearman Correlation (rho)':<30} | {baseline_metrics['spearman']:<12.3f} | {model_metrics['spearman']:<12.3f}"
    )
    print(
        f"{'Rank Position MAE':<30} | {baseline_metrics['mae']:<12.2f} | {model_metrics['mae']:<12.2f}"
    )
    print(
        f"{'Playoff Accuracy':<30} | {baseline_metrics['playoff_acc']*100:<11.1f}% | {model_metrics['playoff_acc']*100:<11.1f}%"
    )
    print("=" * 62)

def _print_overall_standings(test: pd.DataFrame, known: bool = True) -> None:
    display_df = test.copy()
    display_df["pred_league_rank"] = (
        display_df["pred_pts_pct"].rank(ascending=False, method="min").astype(int)
    )
    sorted_league = display_df.sort_values("pred_league_rank")
    season = int(test["year"].iloc[0])

    if not known:
        print(f"\n{'=' * 56}")
        print(f"  NHL PREDICTED OVERALL STANDINGS (Season {season})")
        print(f"{'=' * 56}")
        header = f"{'Pred':<5} {'Team':<6} {'Conf':<5} {'Div':<5} {'Pred Pts%':<11} {'Pred Playoff':<13}"
        print(header)
        print("-" * len(header))
        for _, r in sorted_league.iterrows():
            p_qual = "QUALIFIED" if r["pred_qualified"] else "out"
            print(
                f"{r['pred_league_rank']:>3}   {r['tmID']:^6} {r['confID']:^5} {r['divID']:^5} "
                f"{r['pred_pts_pct']:^11.3f} {p_qual:<13}"
            )
        return

    display_df["true_league_rank"] = (
        display_df["pts_pct"].rank(ascending=False, method="min").astype(int)
    )
    display_df["rank_diff"] = (
        display_df["true_league_rank"] - display_df["pred_league_rank"]
    )
    sorted_league = display_df.sort_values("pred_league_rank")

    print(f"\n{'=' * 95}")
    print(f"  NHL OVERALL STANDINGS & COMPARISON (Season {season})")
    print(f"{'=' * 95}")
    header = (
        f"{'Pred':<5} {'True':<5} {'Diff':<6} {'Team':<6} {'Conf':<5} {'Div':<5} "
        f"{'Pred Pts%':<11} {'True Pts%':<11} {'Pred Playoff':<13} {'True Playoff':<13} {'Match?':<6}"
    )
    print(header)
    print("-" * len(header))

    for _, r in sorted_league.iterrows():
        diff_str = _format_rank_diff(int(r["rank_diff"]))
        p_qual = "QUALIFIED" if r["pred_qualified"] else "out"
        t_qual = "QUALIFIED" if r["qualified"] else "out"
        match_str = "YES" if r["pred_qualified"] == r["qualified"] else "NO"

        print(
            f"{r['pred_league_rank']:>3}   {r['true_league_rank']:>3}   {diff_str:<6} "
            f"{r['tmID']:^6} {r['confID']:^5} {r['divID']:^5} "
            f"{r['pred_pts_pct']:^11.3f} {r['pts_pct']:^11.3f} "
            f"{p_qual:<13} {t_qual:<13} {match_str:^6}"
        )

def _print_conference_standings(test: pd.DataFrame, known: bool = True) -> None:
    for conf in sorted(test["confID"].unique()):
        conf_name = "Eastern Conference" if conf == "EC" else "Western Conference"
        conf_df = test[test["confID"] == conf].sort_values("pred_conf_rank")

        if not known:
            print(f"\n--- Predicted Standings: {conf_name} ---")
            conf_header = (
                f"{'Pred Rank':<10} {'Seed':<6} {'Team':<6} {'Div':<5} "
                f"{'Pred Pts%':<11} {'Pred Playoff':<13}"
            )
            print(conf_header)
            print("-" * len(conf_header))
            for _, row in conf_df.iterrows():
                p_str = "QUALIFIED" if row["pred_qualified"] else "out"
                print(
                    f"{row['pred_conf_rank']:<10} {int(row['playoff_seed']):<6} "
                    f"{row['tmID']:<6} {row['divID']:<5} "
                    f"{row['pred_pts_pct']:<11.3f} {p_str:<13}"
                )
            continue

        print(f"\n--- Standings Comparison: {conf_name} ---")
        conf_header = (
            f"{'Pred Rank':<10} {'Team':<6} {'Div':<5} {'True Rank':<10} {'Rank Diff':<10} "
            f"{'Pred Pts%':<11} {'True Pts%':<11} {'Pred Playoff':<13} {'True Playoff':<13}"
        )
        print(conf_header)
        print("-" * len(conf_header))

        for _, row in conf_df.iterrows():
            c_diff_str = _format_rank_diff(int(row["conf_rank"] - row["pred_conf_rank"]))
            p_str = "QUALIFIED" if row["pred_qualified"] else "out"
            t_str = "QUALIFIED" if row["qualified"] else "out"
            print(
                f"{row['pred_conf_rank']:<10} {row['tmID']:<6} {row['divID']:<5} "
                f"{row['conf_rank']:<10} {c_diff_str:<10} "
                f"{row['pred_pts_pct']:<11.3f} {row['pts_pct']:<11.3f} "
                f"{p_str:<13} {t_str:<13}"
            )

def assign_playoff_seeds(
        df: pd.DataFrame, pts_col: str = "pred_pts_pct"
    ) -> pd.DataFrame:
        """
        Apply official NHL playoff qualification and seeding rules per conference:
        1. Top team in each of the 3 divisions is guaranteed Seeds 1, 2, 3 (sorted by points).
        2. Next 5 highest-point teams in the conference take Wild Card Seeds 4 through 8.
        """
        records = []
        for _conf, conf_df in df.groupby("confID"):
            # top team in each division
            div_winners = (
                conf_df.sort_values(pts_col, ascending=False)
                .groupby("divID")
                .head(1)["tmID"]
            )
            is_winner = conf_df["tmID"].isin(div_winners)

            winners = conf_df[is_winner].sort_values(pts_col, ascending=False)
            wildcards = conf_df[~is_winner].sort_values(pts_col, ascending=False)

            seeded = pd.concat([winners, wildcards])
            seeded["playoff_seed"] = range(1, len(seeded) + 1)
            records.append(seeded)

        out = pd.concat(records)
        out["pred_qualified"] = out["playoff_seed"] <= CONST.PLAYOFF_SPOTS_PER_CONF
        return out
