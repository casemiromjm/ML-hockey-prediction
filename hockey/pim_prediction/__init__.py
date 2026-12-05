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
    predict.display_results(test_results)

    path = predict.save_predictions(test_results)
    print(f"\nPredictions saved to {path}")
