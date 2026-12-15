import argparse

def run_iris():
    import iris_control
    iris_control.start()

def run_voice():
    # A package and an executable script both have this name. Importing by
    # name selects the package, which does not expose the script's start().
    import runpy
    from pathlib import Path
    script = Path(__file__).resolve().with_name('voice_control.py')
    runpy.run_path(str(script))['start']()

def run_hand():
    import hand_control
    hand_control.start()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Smart Cursor Control")
    parser.add_argument("--mode", choices=["iris", "voice", "hand"], required=True, help="Choose control mode")
    args = parser.parse_args()

    if args.mode == "iris":
        run_iris()
    elif args.mode == "voice":
        run_voice()
    elif args.mode == "hand":
        run_hand()
