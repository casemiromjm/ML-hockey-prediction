import os
import argparse

from hockey import list_all_leagues, qualification_prediction as qp
import hockey.constants as CONST

def main():
    handle_cli_args()

    while True:
        clear_terminal()

        print("\n=== Hockey Prediction Tool ===")
        print("1. Regular Season Prediction")
        print("2. List all leagues")
        print("0. Quit")

        try:
            opt = int(input("Your choice: ").strip())
        except ValueError:
            print("Invalid input. Please enter a number.")
            continue

        print()
        match opt:
            case 0:
                print("Exiting...")
                break
            case 1:
                qp.run()
                hold_then_advance("Press enter to comeback to main menu...")
            case 2:
                list_all_leagues()
                hold_then_advance("Press enter to comeback to main menu...")
            case _:
                print("Invalid choice. Try again!")

def clear_terminal():
    return os.system("cls") if os.name == "nt" else os.system("clear")

def hold_then_advance(msg: str = "Press enter to continue...") -> None:
    input(msg)

def handle_cli_args():
    args = _init_args()
    _store_args(args)

def _init_args():
    parser = argparse.ArgumentParser(description="Hockey Prediction Model")

    parser.add_argument("--test-season", "-ts", type=int, default=2009, help="The season the model will try to predict")

    parser.add_argument("--no-retrain", action="store_true", help="If set, we use a stored version of the model. Otherwise, we retrain the model (safer and fairly fast)")

    args = parser.parse_args()

    return args

def _store_args(args):
    CONST.TEST_YEAR = args.test_season
    CONST.NO_RETRAIN_MODEL = args.no_retrain

if __name__ == "__main__":
    main()
