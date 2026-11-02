import os
import argparse

from hockey import list_all_leagues, qualification_prediction as qp
import hockey.constants as CONST

def main():
    args = _init_args()
    CONST.TEST_YEAR = args.test_season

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

def _init_args():
    parser = argparse.ArgumentParser(description="Hockey Prediction Model")
    parser.add_argument("--test-season", "-ts", type=int, default=2009, help="The season the model will try to predict")

    args = parser.parse_args()

    return args

if __name__ == "__main__":
    main()
