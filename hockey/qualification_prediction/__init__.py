from .load import load_nhl_teams

def run() -> None:
    teams = load_nhl_teams()
    print(teams.head())
