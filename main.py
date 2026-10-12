import pandas as pd

def list_all_leagues() -> pd.DataFrame:
    df = pd.read_csv("data/Teams.csv")

    count: pd.Series = df["lgID"].value_counts()
    prop: pd.Series = df["lgID"].value_counts(normalize=True)

    new_df = pd.DataFrame({
        "count": count,
        "proportion": prop,
    })
    print(new_df)

    return new_df

if __name__ == "__main__":
    list_all_leagues()
