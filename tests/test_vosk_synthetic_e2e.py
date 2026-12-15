"""Opt-in Vosk-to-desktop-fake integration test; no real devices are opened."""
import importlib.util
import os
from pathlib import Path
import sys
import types
import unittest
import wave
from unittest.mock import patch

from test_voice_pipeline import load_pipeline

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.environ.get('SMART_CURSOR_SYNTHETIC_WAV'), 'set SMART_CURSOR_SYNTHETIC_WAV for the opt-in Vosk test')
class VoskSyntheticE2E(unittest.TestCase):
    def test_synthetic_move_command_reaches_fake_desktop(self):
        import vosk

        with wave.open(os.environ['SMART_CURSOR_SYNTHETIC_WAV'], 'rb') as wav:
            self.assertEqual((wav.getnchannels(), wav.getsampwidth(), wav.getframerate()), (1, 2, 16000))
            pcm = wav.readframes(wav.getnframes()) + bytes(16000 * 2 * 3)
        self.assertGreater(len(set(pcm)), 1, 'fixture must contain audio, not silence')

        class FakeStream:
            def __init__(self, **kwargs):
                self.callback = kwargs['callback']
            def __enter__(self):
                for offset in range(0, len(pcm), 8000):
                    self.callback(pcm[offset:offset + 8000], 0, None, None)
                return self
            def __exit__(self, *args):
                return False

        # OfflineSTT imports sounddevice and numpy; only RawInputStream is used here.
        # Prevent importing the real sounddevice or opening any input device.
        modules = {'sounddevice': types.SimpleNamespace(RawInputStream=FakeStream),
                   'numpy': types.ModuleType('numpy')}
        spec = importlib.util.spec_from_file_location('offline_stt_under_test', ROOT / 'voice_control/offline_stt.py')
        assert spec is not None and spec.loader is not None
        offline = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(offline)
        vosk.SetLogLevel(-1)
        stt = offline.OfflineSTT(model_path=str(ROOT / 'model'))
        # If no endpoint is produced, fail promptly instead of blocking forever.
        real_get = stt.audio_queue.get
        stt.audio_queue.get = lambda *args, **kwargs: real_get(timeout=1)
        transcript = stt.listen_for_command(duration=10)
        self.assertEqual(transcript, 'move left')
        dispatcher, calls = load_pipeline()
        self.assertTrue(dispatcher.execute_command(transcript))
        self.assertEqual(calls, [('moveRel', -100, 0)])


if __name__ == '__main__':
    unittest.main()
