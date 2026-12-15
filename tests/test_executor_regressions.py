"""Regression coverage with all desktop and speech effects replaced by fakes."""
import unittest
from unittest.mock import patch

from test_parser import load_executor


class ExecutorRegressions(unittest.TestCase):
    def test_dictation_preserves_original_payload(self):
        parser = load_executor().CommandParser()
        self.assertEqual(parser.parse_command('Please TYPE Hello, Jarvis! Can you help me now?'),
                         ('type_text', 'Hello, Jarvis! Can you help me now?'))

    def test_dictation_with_now_prefix_preserves_payload(self):
        parser = load_executor().CommandParser()
        self.assertEqual(parser.parse_command('now write Please help now'),
                         ('type_text', 'Please help now'))

    def test_dictation_with_spaced_prefix_preserves_payload(self):
        parser = load_executor().CommandParser()
        self.assertEqual(parser.parse_command('can   you type Hello now'),
                         ('type_text', 'Hello now'))

    def test_unrecognized_dictation_prefix_does_not_normalize_payload(self):
        parser = load_executor().CommandParser()
        self.assertIsNone(parser.parse_command('can please you type Hello now'))

    def test_common_screenshot_phrases_are_exactly_recognized(self):
        parser = load_executor().CommandParser()
        for phrase in ('take a screenshot', 'take the screenshot', 'capture the screen'):
            with self.subTest(phrase=phrase):
                self.assertEqual(parser.parse_command(phrase), ('take_screenshot', None))
        for phrase in ('do not take a screenshot', 'take a screenshot then click', 'screenshotx'):
            with self.subTest(phrase=phrase):
                self.assertIsNone(parser.parse_command(phrase))

    def test_macos_browser_shortcuts_dispatch_command_keys(self):
        module = load_executor()
        calls = []
        module.executor.press_key = lambda key: calls.append(key) or True
        with patch('sys.platform', 'darwin'):
            controller = module.CommandExecutor()
            for phrase in ('go back', 'go forward', 'refresh', 'reload', 'close tab', 'new tab'):
                self.assertTrue(controller.execute_command(phrase))
        self.assertEqual(calls, ['command+[', 'command+]', 'command+r', 'command+r', 'command+w', 'command+t'])

    def test_non_macos_shortcuts_keep_control_and_alt(self):
        module = load_executor()
        calls = []
        module.executor.press_key = lambda key: calls.append(key) or True
        with patch('sys.platform', 'linux'):
            controller = module.CommandExecutor()
            for phrase in ('go back', 'go forward', 'refresh', 'reload', 'close tab', 'new tab'):
                self.assertTrue(controller.execute_command(phrase))
        self.assertEqual(calls, ['alt+left', 'alt+right', 'f5', 'f5', 'ctrl+w', 'ctrl+t'])
