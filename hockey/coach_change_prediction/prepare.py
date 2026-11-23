import pandas as pd

from hockey.shared import add_standing_metrics

def add_targets(nhl: pd.DataFrame, coaches: pd.DataFrame) -> pd.DataFrame:
    df = add_standing_metrics(nhl)

    changes = coaches.groupby(["year", "tmID"], as_index=False)["stint"].max()
    changes["changed_coach"] = (changes["stint"] > 1).astype(int)
    changes = changes[["year", "tmID", "changed_coach"]]

    return df.merge(changes, on=["year", "tmID"], how="left")


def add_features(nhl: pd.DataFrame, supporting_tables, start_year):
    #TODO
    pass

def _add_team_lag_features(nhl: pd.DataFrame):
    #TODO
    pass

def _add_coach_features(nhl: pd.DataFrame, coaches: pd.DataFrame, awards_coaches: pd.DataFrame):
    #TODO
    pass
