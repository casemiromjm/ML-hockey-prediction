from . import load, features
import hockey.constants as CONST

def run() -> None:
    # loading data from a year before the real start so we have lagged features
    teams = load.load_nhl_teams(CONST.REGULAR_SEASON_PREDICTION_START_YEAR-1)
    supporting_tables = load.load_supporting_tables(CONST.REGULAR_SEASON_PREDICTION_START_YEAR-1)

    teams_with_features = features.add_features(teams, supporting_tables, CONST.REGULAR_SEASON_PREDICTION_START_YEAR)
    print(teams_with_features.head(5))
