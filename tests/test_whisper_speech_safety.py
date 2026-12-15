import queue
import unittest
from contextlib import nullcontext
from unittest.mock import patch

import numpy as np

import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location('whisper_stt_test', Path(__file__).resolve().parents[1] / 'voice_control' / 'offline_whisper_stt.py')
whisper_stt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(whisper_stt)
OfflineWhisperSTT = whisper_stt.OfflineWhisperSTT


def make_stt():
    stt = OfflineWhisperSTT.__new__(OfflineWhisperSTT)
    stt.sample_rate = 16000
    stt.chunk_size = 4096
    stt.channels = 1
    stt.wake_word = 'hey jarvis'
    stt.silence_timeout = 0.02
    stt.command_timeout = 0.05
    stt.audio_queue = queue.Queue()
    return stt


class WhisperSpeechSafetyTests(unittest.TestCase):
    def test_waits_for_complete_utterance_and_preserves_all_audio(self):
        stt = make_stt()
        stt.silence_timeout = 0.05
        ticks = iter(i * 0.01 for i in range(1000))
        chunks = [np.full((64, 1), n, dtype=np.float32) for n in (0.1, 0.2, 0.3, 0.4)]
        def get(*args, **kwargs):
            if chunks:
                return chunks.pop(0)
            raise queue.Empty
        seen = []
        def transcribe(audio):
            seen.append(audio.copy())
            return 'click' if len(audio) < 256 else 'do not click'
        with patch.object(whisper_stt.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=get), patch.object(stt, '_transcribe_audio', side_effect=transcribe), patch.object(whisper_stt.time, 'monotonic', side_effect=lambda: next(ticks)):
            result = stt.listen_for_command(duration=0.2)
        self.assertEqual(result, 'do not click')
        self.assertEqual(len(seen), 1)
        self.assertEqual(len(seen[0]), 256)

    def test_duration_cutoff_does_not_execute_truncated_speech(self):
        stt = make_stt()
        stt.silence_timeout = 1.0
        ticks = iter(i * 0.01 for i in range(1000))
        with patch.object(whisper_stt.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', return_value=np.full((64, 1), 0.2, dtype=np.float32)), patch.object(stt, '_transcribe_audio', return_value='click') as transcribe, patch.object(whisper_stt.time, 'monotonic', side_effect=lambda: next(ticks)):
            self.assertIsNone(stt.listen_for_command(duration=0.1))
        transcribe.assert_not_called()

    def test_dictation_retains_wake_phrases(self):
        stt = make_stt()
        self.assertEqual(stt._clean_text('type say hey jarvis and hello javis'), 'type say hey jarvis and hello javis')

    def test_fast_whisper_also_waits_and_preserves_dictation(self):
        import sys
        import types
        spec = importlib.util.spec_from_file_location('fast_test', Path(__file__).resolve().parents[1] / 'voice_control' / 'fast_whisper_stt.py')
        assert spec and spec.loader
        fast = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'faster_whisper': types.ModuleType('faster_whisper')}):
            spec.loader.exec_module(fast)
        stt = fast.FastWhisperSTT.__new__(fast.FastWhisperSTT)
        stt.sample_rate, stt.chunk_size, stt.channels = 16000, 4096, 1
        stt.wake_word, stt.silence_timeout, stt.audio_queue = 'hey jarvis', 0.05, queue.Queue()
        ticks = iter(i * 0.01 for i in range(1000))
        chunks = [np.full((64, 1), 0.2, dtype=np.float32) for _ in range(4)]
        def get(*args, **kwargs):
            if chunks:
                return chunks.pop(0)
            raise queue.Empty
        seen = []
        def transcribe(audio):
            seen.append(len(audio))
            return 'click' if len(audio) < 256 else 'type hey jarvis'
        with patch.object(fast.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=get), patch.object(stt, '_transcribe_audio', side_effect=transcribe), patch.object(fast.time, 'monotonic', side_effect=lambda: next(ticks)), patch.object(fast.time, 'time', side_effect=lambda: next(ticks)):
            self.assertEqual(stt.listen_for_command(duration=0.2), 'type hey jarvis')
        self.assertEqual(seen, [256])

    def test_vosk_command_waits_and_preserves_final_segments(self):
        import sys
        import types
        import json
        class Recognizer:
            def __init__(self, *args):
                self.count = 0
            def AcceptWaveform(self, audio):
                self.count += 1
                return self.count == 1
            def Result(self):
                return json.dumps({'text': 'type hey jarvis'})
            def PartialResult(self):
                return json.dumps({'partial': 'and more'})
            def FinalResult(self):
                return json.dumps({'text': 'and more'})
        vosk = types.SimpleNamespace(KaldiRecognizer=Recognizer)
        spec = importlib.util.spec_from_file_location('vosk_test', Path(__file__).resolve().parents[1] / 'voice_control' / 'offline_stt.py')
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {'vosk': vosk}):
            spec.loader.exec_module(module)
        stt = module.OfflineSTT.__new__(module.OfflineSTT)
        stt.sample_rate, stt.channels, stt.model = 16000, 1, object()
        stt.wake_word, stt.silence_timeout, stt.audio_queue = 'hey jarvis', 0.05, queue.Queue()
        chunks = [np.full(64, 5000, dtype='<i2').tobytes()] * 2
        def get(*args, **kwargs):
            if chunks:
                return chunks.pop(0)
            raise queue.Empty
        ticks = iter(i * 0.01 for i in range(1000))
        with patch.object(module.sd, 'RawInputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=get), patch.object(module.time, 'monotonic', side_effect=lambda: next(ticks)), patch.object(module.time, 'time', side_effect=lambda: next(ticks)):
            self.assertEqual(stt.listen_for_command(duration=0.2), 'type hey jarvis and more')

    def test_real_vosk_with_optional_synthetic_speech(self):
        import os
        import wave
        from types import SimpleNamespace
        path = os.environ.get('SMART_CURSOR_SYNTHETIC_WAV')
        if not path:
            self.skipTest('set SMART_CURSOR_SYNTHETIC_WAV to a 16 kHz mono PCM16 fixture')
        import vosk
        with wave.open(path, 'rb') as wav:
            self.assertEqual((wav.getframerate(), wav.getnchannels(), wav.getsampwidth()), (16000, 1, 2))
            samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(np.float32) / 32768.0
        vosk.SetLogLevel(-1)
        stt = make_stt()
        stt.vosk_fallback = SimpleNamespace(model=vosk.Model(str(Path(__file__).resolve().parents[1] / 'model')))
        self.assertEqual(stt._transcribe_vosk_fallback(samples), 'move left')

    def test_smart_listen_stops_after_interrupt(self):
        stt = make_stt()
        with patch.object(stt, 'listen_for_wake_word', side_effect=KeyboardInterrupt) as listener:
            stt.smart_listen(lambda command: self.fail('unexpected command'))
        listener.assert_called_once()

    def test_zero_wake_timeout_does_not_wait_or_transcribe(self):
        stt = make_stt()
        with patch.object(whisper_stt.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=RuntimeError('should not wait')) as get:
            self.assertFalse(stt.listen_for_wake_word(timeout=0))
        get.assert_not_called()

    def test_active_audio_is_still_limited_by_command_duration(self):
        stt = make_stt()
        stt.silence_timeout = 0.03
        ticks = iter(i * 0.01 for i in range(1000))
        calls = []
        def get(*args, **kwargs):
            calls.append(1)
            return np.full((64, 1), 0.2, dtype=np.float32)
        with patch.object(whisper_stt.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=get), patch.object(stt, '_transcribe_audio', return_value=''), patch.object(whisper_stt.time, 'monotonic', side_effect=lambda: next(ticks)):
            self.assertIsNone(stt.listen_for_command(duration=0.12))
        self.assertGreaterEqual(len(calls), 3)
        self.assertLess(len(calls), 20)

    def test_command_queue_wait_is_bounded_when_stream_stalls(self):
        stt = make_stt()
        waits = []
        def get(*args, **kwargs):
            waits.append(kwargs.get('timeout'))
            raise queue.Empty
        with patch.object(whisper_stt.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=get):
            self.assertIsNone(stt.listen_for_command(duration=0.03))
        self.assertTrue(waits)
        self.assertTrue(all(wait is not None and 0 < wait <= 0.1 for wait in waits))

    def test_silent_audio_does_not_reset_activity_timeout(self):
        stt = make_stt()
        calls = []
        def get(*args, **kwargs):
            calls.append(1)
            if len(calls) > 100:
                raise AssertionError('silent input never timed out')
            return np.zeros((64, 1), dtype=np.float32)
        ticks = iter(i * 0.01 for i in range(1000))
        with patch.object(whisper_stt.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=get), patch.object(stt, '_transcribe_audio', return_value=''), patch.object(whisper_stt.time, 'monotonic', side_effect=lambda: next(ticks)):
            self.assertIsNone(stt.listen_for_command())
        self.assertLess(len(calls), 100)

    def test_vosk_receives_clipped_pcm16_and_flushes_final_result(self):
        import sys
        from types import SimpleNamespace
        received = []
        class Recognizer:
            def AcceptWaveform(self, audio):
                received.append(audio)
                return False
            def FinalResult(self):
                return '{"text": "move left"}'
        stt = make_stt()
        stt.vosk_fallback = SimpleNamespace(model=object())
        fake_vosk = SimpleNamespace(KaldiRecognizer=lambda model, rate: Recognizer())
        with patch.dict(sys.modules, {'vosk': fake_vosk}):
            result = stt._transcribe_vosk_fallback(np.array([[-2.0], [-1.0], [0.0], [0.5], [1.0], [2.0]], dtype=np.float32))
        self.assertEqual(result, 'move left')
        np.testing.assert_array_equal(np.frombuffer(received[0], dtype='<i2'), [-32768, -32768, 0, 16384, 32767, 32767])

    def test_interrupt_propagates_from_both_listeners(self):
        for listener in ('listen_for_wake_word', 'listen_for_command'):
            with self.subTest(listener=listener):
                stt = make_stt()
                with patch.object(whisper_stt.sd, 'InputStream', return_value=nullcontext()), patch.object(stt.audio_queue, 'get', side_effect=KeyboardInterrupt):
                    with self.assertRaises(KeyboardInterrupt):
                        getattr(stt, listener)()
