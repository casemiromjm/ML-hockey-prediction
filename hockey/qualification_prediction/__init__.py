from . import load, features
import hockey.constants as CONST

def run() -> None:
    teams = load.load_nhl_teams(CONST.REGULAR_SEASON_PREDICTION_START_YEAR)
    supporting_tables = load.load_supporting_tables(CONST.REGULAR_SEASON_PREDICTION_START_YEAR)
    print(teams.head(5))

    teams_with_features = features.add_features(teams)
    print(teams_with_features.head(5))
