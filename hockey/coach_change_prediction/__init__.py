from . import load, prepare

import hockey.constants as CONST

def run() -> None:
    print("Running coach change prediction!")

    print("Loading data...")
    teams, supporting_tables = load.load(CONST.COACH_CHANGE_START_YEAR - 1)

    print("Computing targets...")
    teams = prepare.add_targets(teams, supporting_tables["coaches"])

    print("Attaching features...")
    teams = prepare.add_features(teams, supporting_tables, CONST.COACH_CHANGE_START_YEAR)

    print("Predicting...")
    print("TODO")
