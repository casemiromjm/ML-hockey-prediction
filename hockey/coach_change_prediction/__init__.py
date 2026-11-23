from . import load, features

import hockey.constants as CONST

def run() -> None:
    print("Running coach change prediction!")

    print("Loading data...")
    teams, supporting_tables = load.load(CONST.COACH_CHANGE_START_YEAR - 1)

    print("Computing targets...")
    teams = features.add_targets(teams, supporting_tables["coaches"])
