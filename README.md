# Smart Cursor

Experimental hands-free desktop controls using iris tracking and voice recognition. This is a prototype, not a safety-critical accessibility device. `hand_control.py` is currently empty and the hand mode is not implemented.

## Safety and privacy

Iris mode opens the camera and controls the mouse. Voice mode uses the microphone and can click, type, open applications and websites, change volume and take screenshots. Recognition errors or background speech can trigger unintended actions; a wake word is **not authentication**. Run only in a safe environment, review the code and grant macOS Camera, Microphone and Accessibility permissions deliberately. Keep a physical way to stop the program (Ctrl-C); PyAutoGUI's corner failsafe may apply where used, but has not been validated throughout this application. Don't use this software to control sensitive workflows unattended.

Speech backends and model download scripts may access the network; inspect their documentation and configuration rather than assuming all operation is offline. Voice transcripts can appear in console output and command history; screenshot files may contain sensitive information. Protect or delete those artifacts before sharing.

## Setup and status

From the repository root, create an isolated environment. The base requirements were installed and smoke-tested on macOS arm64 with Python 3.12.8; other Python versions and platforms have not been verified:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The base requirements pin MediaPipe 0.10.21 and NumPy 1.26.4 for the legacy FaceMesh API, one OpenCV distribution, `pynput`, and the voice package's import dependencies. They are not a fully locked transitive dependency set. On the tested machine, `pip check` reports `mediapipe 0.10.21 is not supported on this platform`: the downloaded universal2 wheel declares an x86_64-only internal WHEEL tag, although imports and the FaceMesh API check succeeded on arm64. This warning is not a hardware test. `pyttsx3` pulls the full PyObjC distribution on macOS. Voice mode uses an offline Whisper backend whose additional packages and model setup are described in [OFFLINE_WHISPER_GUIDE.md](OFFLINE_WHISPER_GUIDE.md); those optional dependencies and model loading have not been verified. Review setup scripts before running: they install packages and download models. The Vosk model bundled under `model/` has its own Apache 2.0 license and notice; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Show the CLI without activating devices:

```sh
python main.py --help
```

After separately verifying dependencies, permissions and the safety warnings above, the experimental entry points are `python main.py --mode iris` and `python main.py --mode voice`. Neither mode has been hardware-tested as part of this preparation. The other historical README files may be outdated; do not treat their performance or zero-false-trigger claims as verified.

## Hardware-free tests

```sh
python -m unittest discover -s tests -v
```

The hardware-free suite checks synthetic text through the real parser and dispatcher against a recording PyAutoGUI substitute. An optional test also feeds generated speech through Vosk; see [OFFLINE_SMOKE_REPORT.md](OFFLINE_SMOKE_REPORT.md) for setup and limitations. These tests do not verify microphone, camera, real desktop control, or the full application loop. Browser shortcuts use Command on macOS and Ctrl/Alt elsewhere, but have not been validated in real applications. Existing top-level `test_*.py` scripts may use hardware or download/load models; do not run them unattended. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Release status

Project-authored code and documentation are intended to be licensed under the [MIT License](LICENSE). Third-party components, including the bundled Vosk model, have separate terms; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Before publication, the owner must confirm the named copyright holder and rights to all project-authored material and contributions, and review the remaining release blockers in [RELEASE_PREP.md](RELEASE_PREP.md).
