"""Entrypoint tests that do not launch devices or desktop controls."""
import importlib.util
import pathlib
import unittest
from unittest.mock import Mock, patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('entrypoint_under_test', ROOT / 'main.py')
assert spec and spec.loader
main = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main)


class EntryPointTests(unittest.TestCase):
    def test_voice_mode_loads_voice_script_not_same_named_package(self):
        start = Mock()
        with patch.dict('sys.modules', {'voice_control': object()}), \
             patch('runpy.run_path', return_value={'start': start}) as run_path:
            main.run_voice()
        run_path.assert_called_once_with(str(ROOT / 'voice_control.py'))
        start.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
