# This file makes voice_control a Python package
# You can expose main modules here for convenient imports

from .offline_stt import OfflineSTT
from .commands import move_cursor, click_mouse, open_app, control_volume
from .executor import process_command, speak

__all__ = [
    "OfflineSTT",
    "move_cursor",
    "click_mouse",
    "open_app",
    "control_volume",
    "process_command",
    "speak"
]
