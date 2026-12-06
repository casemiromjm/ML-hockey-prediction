import os
import argparse
from collections.abc import Callable

from hockey import list_all_leagues, qualification_prediction as qp, coach_change_prediction as cc, pim_prediction as pim
import hockey.constants as CONST

MENU_ITEMS: list[tuple[str, Callable[[], object | None]]] = [
    ("Regular Season Prediction", qp.run),
    ("Coach Change Prediction", cc.run),
    ("Penalty Minutes (PIM) Prediction", pim.run),
    ("List all leagues", list_all_leagues),
]

def main():
    handle_cli_args()

    while True:
        clear_terminal()

        print("\n=== Hockey Prediction Tool ===")
        for idx, (label, _) in enumerate(MENU_ITEMS, start=1):
            print(f"{idx}. {label}")
        print("0. Quit")

        try:
            opt = int(input("Your choice: ").strip())
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        print()
        if opt == 0:
            print("Exiting...")
            exit()
        elif opt >= 1 and opt <= len(MENU_ITEMS):
            _, action = MENU_ITEMS[opt - 1]
            action()
            hold_then_advance("Press enter to comeback to main menu...")
        else:
            print("Invalid choice. Try again!")
            hold_then_advance("Press enter to try again...")

def clear_terminal():
    return os.system("cls") if os.name == "nt" else os.system("clear")

def hold_then_advance(msg: str = "Press enter to continue...") -> None:
    input(msg)

def handle_cli_args():
    args = _init_args()
    _store_args(args)

def _init_args():
    parser = argparse.ArgumentParser(description="Hockey Prediction Model")

    parser.add_argument("--test-season", "-ts", type=int, default=2010, help="The season the model will try to predict")
    parser.add_argument("--team", "-t", type=str.upper, default=None, help="Filter PIM predictions to a single team and skip saving CSV")
    parser.add_argument("--demo", "-d", action="store_true", help="Demo mode: shortcut for --team PHI")

    args = parser.parse_args()

    return args

def _store_args(args):
    CONST.TEST_YEAR = args.test_season
    CONST.PIM_TEAM_FILTER = "PHI" if args.demo else args.team

if __name__ == "__main__":
    main()
