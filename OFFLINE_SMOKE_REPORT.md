# Offline inference smoke and model provenance

This supplements `RELEASE_PREP.md`; its earlier “no inference” and “model identity not verified” statements describe prior checks and are superseded by this report. For current license and notices see `THIRD_PARTY_NOTICES.md`. It does not change the overall not-ready-for-release assessment.

## Real inference, without device access

On macOS arm64 / Apple M2, Python 3.11.15, in a separate scratch virtual environment, the following ran from the project root with `PYTHONPATH` and `VIRTUAL_ENV` unset and `PYTHONNOUSERSITE=1`. MediaPipe 0.10.21 and Vosk 0.3.44 were installed in that isolated environment; its NumPy was 1.26.4 and OpenCV contrib 4.11.0.86 (not the project's 4.10.0.84 pin). It was not a complete requirements installation.

```python
import json
import numpy as np
import mediapipe as mp
import vosk

image = np.zeros((480, 640, 3), dtype=np.uint8)
with mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=True) as mesh:
    result = mesh.process(image)
    assert result.multi_face_landmarks is None

vosk.SetLogLevel(-1)
model = vosk.Model('model')
recognizer = vosk.KaldiRecognizer(model, 16000)
recognizer.AcceptWaveform(bytes(16000 * 2))  # one second of 16-bit mono silence
assert json.loads(recognizer.FinalResult()).get('text') == ''
```

The script exited 0: FaceMesh initialized and processed the blank RGB image with no detected faces; Vosk loaded the bundled model and processed synthetic silence with an empty transcript. MediaPipe logged XNNPACK CPU delegate creation and two feedback-tensor warnings. No camera, microphone, GUI, UI automation, personal data, permission request, or model download was needed to run this inference. This is direct library inference, not the application's full control pipeline. A blank frame tests only the no-face path, and silence does not test real speech recognition, landmark correctness, cursor safety, or permissions.

A first attempt in the earlier Python 3.12 scratch environment failed at MediaPipe import because `packaging` was missing; its current `pip check` reported multiple missing dependencies plus the MediaPipe platform warning. The cause of the environment changing since the earlier report is unknown; it was left unmodified. Consequently this report does not claim a current successful 3.12 inference or complete 3.12 environment.

## Bundled Vosk model identity

For provenance only, independently of the offline smoke, the 41,205,931-byte official [Vosk small English 0.15 archive](https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip) was downloaded to scratch. Its MD5 `09ab50ccd62b674cbaa231b825f9c1cb` matches the publisher's [model-list JSON](https://alphacephei.com/vosk/models/model-list.json); its SHA-256 was `30f26242c4eb449f948e42cb302dd7a686cb29a3423a8367f99ff41780942498`. Comparing relative file paths and SHA-256 of every file in the ZIP against `model/` found 14 files in each, no extra/missing files, and zero mismatches. Thus the bundled files match that specific official archive; this is stronger evidence than matching reported accuracy metrics. The official [model list](https://alphacephei.com/vosk/models) labels it Apache 2.0, but the local model directory contains no license text. Before distribution, review and satisfy applicable license and notice obligations; the project's own license and rights remain undecided.

## Python 3.11 pip check

A fresh scratch venv was created using `/opt/homebrew/bin/python3.11`; `pip install 'mediapipe==0.10.21'` succeeded. `python -m pip check` (pip 26.1.2) exited 1 with `mediapipe 0.10.21 is not supported on this platform`, both before and after adding Vosk. The installed wheel's `WHEEL` metadata states `Tag: cp311-cp311-macosx_14_0_x86_64`, despite running arm64. FaceMesh nevertheless ran on the synthetic input above; successful execution does not resolve or validate the metadata inconsistency. Other project dependencies were not installed in this venv, so this is not a full Python 3.11 requirements or application validation.

No push, publication, device interaction, or source-code change was performed in these checks. Scratch files and environments are temporary and may be pruned.

## Synthetic speech through the application command path

On macOS arm64, Python 3.12.8, Vosk 0.3.44 and the bundled model, `tests/test_vosk_synthetic_e2e.py` passed with generated speech saying **“move left”**. The real `OfflineSTT.listen_for_command`, Vosk recognizer, parser, dispatcher, and command action produced the expected fake `moveRel(-100, 0)`. The sounddevice stream and desktop/TTS are fakes; the test verifies the exact recognized transcript before dispatch. The 14-test `tests/` suite passed with this opt-in test enabled; `pip check` reported no broken requirements in this minimal environment.

Reproduce from the project root on macOS with the locally installed Samantha voice, `ffmpeg`, and the bundled model. The `say -o` command writes audio to a file rather than playing it. The generated fixture and venv remain in scratch and may be pruned. Installing Vosk and its dependencies may access the network; no credentials are needed.

```sh
mkdir -p $HOME/.cache/smart-cursor-e2e
python3 -m venv $HOME/.cache/smart-cursor-e2e/venv
env -u PYTHONPATH -u VIRTUAL_ENV PYTHONNOUSERSITE=1 $HOME/.cache/smart-cursor-e2e/venv/bin/python -m pip install 'vosk==0.3.44'
/usr/bin/say -v Samantha -o $HOME/.cache/smart-cursor-e2e/move.aiff 'move left'
ffmpeg -nostdin -v error -y -i $HOME/.cache/smart-cursor-e2e/move.aiff -ar 16000 -ac 1 -c:a pcm_s16le $HOME/.cache/smart-cursor-e2e/move.wav
env -u PYTHONPATH -u VIRTUAL_ENV PYTHONNOUSERSITE=1 SMART_CURSOR_SYNTHETIC_WAV=$HOME/.cache/smart-cursor-e2e/move.wav $HOME/.cache/smart-cursor-e2e/venv/bin/python -m unittest discover -s tests -v
```

## Capture safety regression follow-up

The current synthetic suite covers both Whisper command listeners and the Vosk listener using fake streams: no partial transcript is dispatched, accumulated speech is kept until the configured silence interval, and wake phrases in command text are retained. If the maximum duration arrives before the silence interval, the command is discarded rather than executing a truncated utterance. A real Vosk model also processed the generated `move left` fixture and dispatched only to a fake desktop. With the opt-in fixture enabled, 42 tests passed; the Whisper models, audio devices, real desktop, and OS permissions were not exercised.

These tests do not establish safe real-world recognition. The fixed RMS silence threshold can misclassify quiet speech or noise, a long natural pause can split speech, and recognition can still be wrong or hallucinated. Audio queue carryover between wake and command phases and continuous-loop behavior need real-world evaluation; avoid unattended or consequential actions. Capture and transcription still depend on timing and configured timeouts. No camera, microphone, audio output, or desktop control was activated.

This is a single synthetic utterance, not a human speech accuracy evaluation. It bypasses wake-word detection and the real capture device, speech output, desktop permissions and OS-level input, as well as the continuous application loop and camera; it does not establish end-to-end readiness on real hardware. Different OS voices or model versions may recognize it differently. Without `SMART_CURSOR_SYNTHETIC_WAV`, the test is skipped, not passed as speech coverage. `No production behavior changed` referred to the earlier smoke check, not the subsequent capture safety follow-up.
