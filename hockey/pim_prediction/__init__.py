from . import load, prepare, predict

import hockey.constants as CONST

def run() -> None:
    print("Running penalty minutes (PIM) prediction!")

    print("Loading data...")
    data = load.load(CONST.TEST_YEAR)

    print("Attaching features and targets...")
    players = prepare.build_dataset(data, CONST.TEST_YEAR, CONST.PIM_START_YEAR)

    print("Predicting...")
    test_results = predict.predict_season(players, test_year=CONST.TEST_YEAR)

    if CONST.PIM_TEAM_FILTER:
        filtered =  test_results[test_results["tmID"] == CONST.PIM_TEAM_FILTER]

        if filtered.empty:
            print(f"\nNo players found for team '{CONST.PIM_TEAM_FILTER}' in season {CONST.TEST_YEAR}.")
            return

        predict.display_results(filtered, top=len(filtered))
    else:
        predict.display_results(test_results)
        path = predict.save_predictions(test_results)
        print(f"\nPredictions saved to {path}")
