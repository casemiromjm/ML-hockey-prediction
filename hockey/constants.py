from pathlib import Path

# DIRS
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TEST_SEASON_DIR = DATA_DIR / "hockey_test_season"
PREDICTIONS_DIR = DATA_DIR / "predictions"

# General Constants
LEAGUE = "NHL"
TEST_YEAR = 2010
DEMO_MODE = False

# qualification_prediction constants
REGULAR_SEASON_PREDICTION_START_YEAR = 1990
PLAYOFF_SPOTS_PER_CONF = 8
RIDGE_ALPHA = 500

# coach_change constants
COACH_CHANGE_START_YEAR = 1979

# pim constants
PIM_START_YEAR = 1995
PIM_TEAM_FILTER: str | None = None
