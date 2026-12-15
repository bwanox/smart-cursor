"""Synthetic command-layer safety tests; never access the desktop or audio."""
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import Mock, patch

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_commands():
    desktop = types.SimpleNamespace(size=lambda: (800, 600), position=lambda: (1, 1),
                                    click=Mock(), doubleClick=Mock(), typewrite=Mock())
    speak = Mock()
    spec = importlib.util.spec_from_file_location('safety_commands', ROOT / 'voice_control/commands.py')
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {'pyautogui': desktop, 'voice_control.tts': types.SimpleNamespace(speak=speak)}):
        spec.loader.exec_module(module)
    return module, desktop, speak


class CommandSafetyTests(unittest.TestCase):
    def setUp(self):
        self.commands, self.desktop, self.speak = load_commands()
        self.executor = self.commands.CommandExecutor()

    def test_invalid_mouse_button_never_clicks(self):
        for double in (False, True):
            with self.subTest(double=double):
                self.assertFalse(self.executor.click_mouse('invalid', double))
        self.desktop.click.assert_not_called()
        self.desktop.doubleClick.assert_not_called()

    def test_supported_mouse_buttons_still_click(self):
        for button in ('left', 'right', 'middle'):
            for double in (False, True):
                with self.subTest(button=button, double=double):
                    self.assertTrue(self.executor.click_mouse(button, double))
        self.assertEqual(self.desktop.click.call_count, 3)
        self.assertEqual(self.desktop.doubleClick.call_count, 3)

    def test_typed_text_is_not_spoken(self):
        secret = 'synthetic confidential phrase'
        self.assertTrue(self.executor.type_text(secret))
        self.desktop.typewrite.assert_called_once_with(secret, interval=0.05)
        self.assertTrue(self.speak.called)
        self.assertNotIn(secret, str(self.speak.call_args_list))

    def test_type_exception_does_not_expose_text(self):
        secret = 'synthetic confidential phrase'
        self.desktop.typewrite.side_effect = ValueError(secret)
        with patch('builtins.print') as output:
            self.assertFalse(self.executor.type_text(secret))
        self.assertNotIn(secret, str(output.call_args_list))
        self.assertNotIn(secret, str(self.speak.call_args_list))

    def test_browser_success_still_reported(self):
        with patch.object(self.commands.webbrowser, 'open', return_value=True):
            self.assertTrue(self.executor.open_website('example.com'))

    def test_browser_failure_is_not_reported_as_success(self):
        with patch.object(self.commands.webbrowser, 'open', return_value=False) as open_browser:
            self.assertFalse(self.executor.open_website('example.com'))
        open_browser.assert_called_once_with('https://example.com')
        self.assertFalse(any('Opening' in str(call) for call in self.speak.call_args_list))

    def test_volume_failure_is_not_reported_as_success(self):
        self.executor.system = 'Darwin'
        for action in ('up', 'down', 'mute', 'unmute', 'set 50'):
            with self.subTest(action=action), patch.object(self.commands.os, 'system', return_value=1):
                self.speak.reset_mock()
                self.assertFalse(self.executor.control_volume(action))
                self.assertFalse(any(word in str(self.speak.call_args_list) for word in
                                     ('increased', 'decreased', 'Muted', 'Unmuted', 'set to')))

    def test_volume_success_still_reported(self):
        self.executor.system = 'Darwin'
        with patch.object(self.commands.os, 'system', return_value=0):
            self.assertTrue(self.executor.control_volume('up'))


if __name__ == '__main__':
    unittest.main()
