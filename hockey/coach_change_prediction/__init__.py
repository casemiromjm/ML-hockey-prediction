from . import load, prepare, predict

import hockey.constants as CONST

def run() -> None:
    print("Running coach change prediction!")

    print("Loading data...")
    teams, supporting_tables = load.load(CONST.COACH_CHANGE_START_YEAR - 1)

    print("Computing targets...")
    teams = prepare.add_targets(teams, supporting_tables["coaches"])

    print("Attaching features...")
    teams_with_features = prepare.add_features(teams, supporting_tables, CONST.COACH_CHANGE_START_YEAR)

    print("Predicting...")
    # print(predict._evaluate(teams_with_features, ))
    # test_results = predict.predict_season(teams_with_features, test_year=CONST.TEST_YEAR)
    # predict.display_results(test_results)
