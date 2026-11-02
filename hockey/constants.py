from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

NO_RETRAIN_MODEL = False

LEAGUE = "NHL"
REGULAR_SEASON_PREDICTION_START_YEAR = 1995
TEST_YEAR = 2009
PLAYOFF_SPOTS_PER_CONF = 8
