"""CSBank - Computer Science Bank. Entry point.

    python main.py          -> graphical app (Tkinter)
    python main.py --cli    -> console app
    python main.py --data some/file.json   -> use a different data file
"""
import argparse


def main():
    parser = argparse.ArgumentParser(description="CSBank - Bank Account Simulator")
    parser.add_argument("--cli", action="store_true", help="run the console version")
    parser.add_argument("--data", help="path to the JSON data file")
    args = parser.parse_args()

    if not args.cli:
        try:
            from csbank.gui import launch
        except ImportError:
            print("Tkinter is not available on this computer - starting console mode.")
        else:
            launch(args.data)
            return
    from csbank.cli import run
    run(args.data)


if __name__ == "__main__":
    main()
