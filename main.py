import argparse

def run_iris():
    import iris_control
    iris_control.start()

def run_voice():
    import voice_control
    voice_control.start()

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
