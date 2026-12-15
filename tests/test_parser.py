"""Hardware-free regression tests for the voice command parser."""
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]


def load_executor():
    package = types.ModuleType('voice_control')
    package.__path__ = [str(ROOT / 'voice_control')]
    offline = types.ModuleType('voice_control.offline_stt')
    offline.OfflineSTT = object
    commands = types.ModuleType('voice_control.commands')
    commands.executor = types.SimpleNamespace()
    tts = types.ModuleType('voice_control.tts')
    for name in ('speak', 'stop_speech', 'get_voice_info', 'list_voices'):
        setattr(tts, name, lambda *args, **kwargs: None)
    modules = {'voice_control': package, 'voice_control.offline_stt': offline,
               'voice_control.commands': commands, 'voice_control.tts': tts}
    with patch.dict(sys.modules, modules):
        spec = importlib.util.spec_from_file_location('parser_under_test', ROOT / 'voice_control/executor.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


class ParserTests(unittest.TestCase):
    def test_move_amount_is_not_discarded(self):
        parser = load_executor().CommandParser()
        self.assertEqual(parser.parse_command('move left 250'), ('move_cursor', ('left', 250)))

    def test_website_takes_priority_over_app(self):
        parser = load_executor().CommandParser()
        for text, site in [('open example.com', 'example.com'), ('open github', 'github'), ('go to example.org', 'example.org')]:
            with self.subTest(text=text):
                self.assertEqual(parser.parse_command(text), ('open_website', site))

    def test_scroll_amount_is_passed_to_executor(self):
        module = load_executor()
        calls = []
        module.executor.scroll = lambda *args: calls.append(args) or True
        self.assertTrue(module.CommandExecutor().execute_command('scroll down 7'))
        self.assertEqual(calls, [('down', 7)])

    def test_numeric_volume_uses_executor_format_and_rejects_out_of_range(self):
        parser = load_executor().CommandParser()
        for text, result in [('set volume 0', ('control_volume', 'set 0')), ('volume 100', ('control_volume', 'set 100')), ('set volume 101', None)]:
            with self.subTest(text=text):
                self.assertEqual(parser.parse_command(text), result)

    def test_unmatched_fuzzy_phrases_never_produce_actions(self):
        parser = load_executor().CommandParser()
        for text in ('clik', 'clicking', 'screenshotx', 'refres'):
            with self.subTest(text=text):
                self.assertIsNone(parser.parse_command(text))

    def test_partial_or_negated_commands_are_not_executed(self):
        parser = load_executor().CommandParser()
        for text in ('do not click', 'click then screenshot', 'scroll down 7 extra', 'open example.com.evil', 'open website example.xyz'):
            with self.subTest(text=text):
                self.assertIsNone(parser.parse_command(text))

    def test_website_alias_is_expanded_before_execution(self):
        module = load_executor()
        calls = []
        module.executor.open_website = lambda url: calls.append(url) or True
        self.assertTrue(module.CommandExecutor().execute_command('open github'))
        self.assertEqual(calls, ['github.com'])

    def test_right_click_is_not_left_click(self):
        parser = load_executor().CommandParser()
        self.assertEqual(parser.parse_command('right click'), ('click_mouse', 'right'))


if __name__ == '__main__':
    unittest.main()
