from pathlib import Path

# DIRS
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# General Constants
NO_RETRAIN_MODEL = False
LEAGUE = "NHL"
TEST_YEAR = 2009

# qualification_prediction constants
REGULAR_SEASON_PREDICTION_START_YEAR = 1995
PLAYOFF_SPOTS_PER_CONF = 8
RIDGE_ALPHA = 500

# coach_change constants
COACH_CHANGE_START_YEAR = 1979

# pim constants
PIM_START_YEAR = 1995
TEST_SEASON_DIR = BASE_DIR / "hockey_test_season"
PREDICTIONS_DIR = BASE_DIR / "predictions"
