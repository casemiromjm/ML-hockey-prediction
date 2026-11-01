import os

from hockey import list_all_leagues, qualification_prediction as qp

def main():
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
                teams = qp.load_data()
                print(teams.head())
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

if __name__ == "__main__":
    main()
