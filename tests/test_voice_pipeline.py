"""Exercise parsing and both executor layers without desktop or audio access."""
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import patch

from test_parser import load_executor

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_pipeline():
    calls = []
    desktop = types.SimpleNamespace(
        size=lambda: (800, 600),
        position=lambda: (100, 100),
        hotkey=lambda *keys: calls.append(('hotkey', keys)),
        press=lambda key: calls.append(('press', key)),
        moveRel=lambda x, y, duration: calls.append(('moveRel', x, y)),
    )
    tts = types.SimpleNamespace(speak=lambda text: None)
    spec = importlib.util.spec_from_file_location('commands_under_test', ROOT / 'voice_control/commands.py')
    assert spec is not None and spec.loader is not None
    commands = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {'pyautogui': desktop, 'voice_control.tts': tts}):
        spec.loader.exec_module(commands)
    dispatcher = load_executor()
    setattr(dispatcher, 'executor', commands.executor)
    return dispatcher.CommandExecutor(), calls


class VoicePipelineTests(unittest.TestCase):
    def test_synthetic_utterance_reaches_real_action_layer(self):
        pipeline, calls = load_pipeline()
        self.assertTrue(pipeline.execute_command('move left 250'))
        self.assertEqual(calls, [('moveRel', -250, 0)])

    def test_unrecognized_synthetic_utterance_does_not_reach_desktop(self):
        pipeline, calls = load_pipeline()
        self.assertFalse(pipeline.execute_command('do not click'))
        self.assertEqual(calls, [])

    def test_system_command_uses_a_key_combination(self):
        pipeline, calls = load_pipeline()
        with patch('sys.platform', 'darwin'):
            self.assertTrue(pipeline.execute_command('new tab'))
        self.assertEqual(calls, [('hotkey', ('command', 't'))])

    def test_system_command_reports_action_failure(self):
        pipeline, calls = load_pipeline()
        with patch.object(pipeline._execute_system_command.__globals__['executor'], 'press_key', return_value=False):
            self.assertFalse(pipeline.execute_command('new tab'))


if __name__ == '__main__':
    unittest.main()
