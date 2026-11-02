from . import load, features, predict
import hockey.constants as CONST

def run() -> None:
    print("Loading data...")
    # loading data from a year before the real start so we have lagged features
    teams = load.load_nhl_teams(CONST.REGULAR_SEASON_PREDICTION_START_YEAR - 1)
    supporting_tables = load.load_supporting_tables(
        CONST.REGULAR_SEASON_PREDICTION_START_YEAR - 1
    )

    print("Attaching features...")
    teams_with_features = features.add_features(
        teams, supporting_tables, CONST.REGULAR_SEASON_PREDICTION_START_YEAR
    )

    print("Predicting target season...")
    test_results = predict.predict_season(
        teams_with_features, test_year=CONST.TEST_YEAR
    )
    predict.display_results(test_results)

