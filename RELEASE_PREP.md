# Release preparation notes

## Status: not ready for public release

- A draft [MIT license](LICENSE) names Bilal Sahili based on Git authorship; the owner must confirm that name, ownership, authority and rights to all project-authored material and any contributions before release. Git author names alone do not establish ownership. The bundled Vosk model matches the official archive and is Apache 2.0; its copyright notice, license copy and provenance are documented in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Dependency and optional model terms still require review.
- The original Git history is intact. The initial commit includes personal local home paths in `OFFLINE_WHISPER_GUIDE.md` and `SETUP_FAST_WHISPER.md`; these paths were removed from the current files, but remain visible in history. Assess that exposure with the owner before publication. Any history rewrite or key rotation requires a separate decision; neither was done.
- The base dependencies were installed in a clean isolated macOS arm64 Python 3.12.8 environment; see the install verification below for a MediaPipe wheel-tag warning. Other platforms and Python versions, optional Whisper dependencies and model format/setup remain unverified. Existing setup scripts install dependencies/download models. Avoid global installs.
- Device operation, actual voice recognition, cursor safety and platform permissions have not been tested. Hand mode is an empty stub. Some existing tests are interactive or device-facing.
- Command execution is powerful and protective settings are unverified. The documented website/scroll precedence, volume-format and parameterless-fuzzy cases now have hardware-free regression tests and fixes. Parsing uses whole-utterance matching after normalization, and no fuzzy action fallback. This is not a complete safety boundary: normalization removes filler words anywhere (including from dictated content); app names and other commands remain powerful, accidental recognition is possible, and limits/confirmation/permissions and executor behavior need review. Wake words are not authorization. Do not use unattended or on sensitive interfaces; hardware operation requires explicit permission.
- Establish a private vulnerability reporting channel and contribution terms before inviting external reports or contributions.

## Secret and privacy review

A local, limited regex scan covered all 44 named reachable blobs (one commit, six identified as binary) and all 49 tracked/non-ignored working-tree files present at scan time. Patterns looked for private-key headers, selected GitHub/AWS/Slack token formats, common quoted credential assignments and local macOS home paths. No matching credential patterns were found; the two history-only path findings above remain. The scan does not establish that there are no secrets: other credential formats, binary/model contents, Git metadata beyond named blobs, and sensitive context require further review. Scan script is a temporary local scratch artifact, not a maintained security scanner; use an established secret scanner before release.

## Verification performed

Python 3.12.8 in a newly created `.venv`, with no third-party packages installed:

- `.venv/bin/python -m unittest discover -s tests -v` — 3 hardware-free tests passed. Right-click, explicit movement distance and voice entrypoint regressions were observed failing before their fixes. Device modules and entrypoint loading are stubbed; these are not integration tests.
- `.venv/bin/python main.py --help` — succeeded without opening devices.
- `.venv/bin/python -m compileall -q main.py voice_control tests` — succeeded; syntax-only check.
- `git diff --check` — succeeded for tracked changes.
- `git rev-parse --is-shallow-repository` — `false`; the cloned remote's reachable history was not shallow.

Changes remain local and uncommitted. No push, publication, remote history or visibility change was performed.

## Additional release investigation

- The bundled `model/README` says Copyright 2020 Alpha Cephei Inc. and reports 10.38 TED-LIUM / 9.85 LibriSpeech. The [official Vosk model list](https://alphacephei.com/vosk/models) reports these exact metrics for `vosk-model-small-en-us-0.15` and labels that model Apache 2.0. This is evidence of a likely match, not a verified binary identity: no upstream archive/checksum comparison was performed, the bundled README does not name the version, and no license text is bundled. Verify provenance and identity and satisfy applicable license/notice terms before distribution; project code licensing remains undecided.
- Initially, on macOS arm64, Python 3.12.8, isolated `.venv/bin/python -m pip install -r requirements.txt` failed: `ERROR: No matching distribution found for mediapipe==0.10.14`. The original snapshot also omitted `pynput` and requested unavailable `vosk>=0.3.45` for this platform. It has since been replaced with a smaller base dependency set; see the later verification below.
- Safe real entrypoint smoke: `.venv/bin/python main.py --help` exited 0 and displayed its usage; it does not import device modules or exercise a mode. No microphone, camera, UI control, device permissions, downloads of models, or voice commands were exercised. The tests stub device-facing imports and executor calls.
- Gitleaks v8.28.0 was built in a scratch location and run with 100% redaction: `gitleaks dir` on the working tree and `gitleaks git --log-opts=--all` on reachable history both exited 0 with 0 findings. No credentials were emitted. Default scanner rules and exclusions apply; binary/model content, archives, unsupported formats, ignored material and unreachable Git objects are not comprehensively reviewed. This does not establish absence of secrets or resolve the known history-only personal paths. Re-run after further changes and review findings privately.
- Broader regression coverage still needed for adversarial input and execution policy; for example, whole-utterance parsing alone does not distinguish intentional from accidentally recognized valid commands. App names containing periods and unsupported website forms now fail closed rather than being guessed, a deliberate compatibility change.

## Base dependency verification

- In a fresh isolated Python 3.12.8 venv on macOS arm64, with inherited `PYTHONPATH` and `VIRTUAL_ENV` unset and user site disabled, `python -m pip install -q -r requirements.txt` exited 0. Pins include MediaPipe 0.10.21, NumPy 1.26.4, OpenCV contrib 4.10.0.84 and Vosk 0.3.44; transitive packages are not locked. The `pyttsx3` dependency pulls the full PyObjC distribution.
- `python -m pip check` exited 1: `mediapipe 0.10.21 is not supported on this platform`. The selected `macosx_11_0_universal2` wheel contains an internal `cp312-cp312-macosx_14_0_x86_64` tag. This metadata mismatch remains unresolved; do not regard pip check as passing. MediaPipe 0.10.18 and 0.10.20 wheels inspected had the same internal tag.
- In that environment, importing `cv2`, `mediapipe`, `numpy`, `vosk`, `sounddevice` and `pyttsx3` succeeded; `cv2` reported 4.10.0, MediaPipe 0.10.21, NumPy 1.26.4, and `mp.solutions.face_mesh` existed. `import iris_control` succeeded, with `FaceMesh` present; `start()` was not called. `python main.py --help` exited 0. `python -m unittest discover -s tests -v` ran 9 tests, all OK; device-facing behavior was stubbed.
- These checks do not exercise a camera, microphone, desktop control, speech engine, inference or downloaded model. Python 3.11 and other versions/platforms were not tested. Optional Whisper requirements/model setup are not validated; base installation alone is not proof that voice mode works.

## Hardware-free voice pipeline regression

- `.venv/bin/python -m unittest discover -s tests -v` now runs 13 tests successfully. Synthetic recognized text goes through the real parser, dispatcher and desktop action methods. A recording PyAutoGUI substitute intercepts desktop calls; TTS and device-facing imports are stubbed. This is a component integration test, not audio-to-desktop end-to-end verification. It covers movement, shortcuts, rejection and action failure.
- Two regressions failed before the fix: combinations such as `ctrl+t` were passed to `press` as one key, and system commands reported success even if the action failed. Combinations now use `hotkey` and failures propagate. Ctrl/Alt shortcuts are not validated on macOS or other applications; actual desktop operation remains untested.
- The current repository `.venv` does not contain Vosk, so no real speech-model inference was attempted in this environment. The earlier base-install check above was in a separate fresh environment. No device access, model download or desktop action was performed.

## Licensing and history recheck

The sections above describe earlier snapshots; current licensing and provenance are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The official Vosk archive contains 14 files, all matching `model/` by path and SHA-256, and contains no separate LICENSE or NOTICE file. The Apache license text has now been added separately; the original model README is unchanged.

The remote advertised only `main` and `prep/open-source-readiness`, whose tips matched local refs. The non-shallow local repository's two reachable commits were scanned by Gitleaks v8.28.0 (`git --log-opts=--all`) and the working tree by `gitleaks dir`, both with redaction: zero findings. A separate limited home-path/email pattern scan of all 67 unique reachable path/blob pairs found home paths only in the two historical guides named above; six binary blobs were skipped. Hidden, unadvertised or inaccessible remote refs, unreachable objects, Git metadata and non-text payloads were not comprehensively reviewed. A clean scan is not proof of no secrets or personal information. Owner approval is required to expose or remediate the historical paths; no history was rewritten.

In a fresh Python 3.12 scratch venv containing NumPy 1.26.4, sounddevice 0.5.2 and Vosk 0.3.44, with inherited Python paths and user site disabled, the hardware-free suite ran 42 tests successfully with two opt-in synthetic-speech tests skipped. `main.py --help`, compileall and `git diff --check` also succeeded. These checks do not validate a full requirements install, Whisper models, microphones, cameras, or desktop actions.
