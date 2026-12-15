from voice_control.offline_stt import OfflineSTT
from voice_control.commands import executor
from voice_control.tts import speak as enhanced_speak, stop_speech, get_voice_info, list_voices
import re
import sys

from typing import Dict, List, Tuple, Optional
import time

def speak(text: str):
    """Speak text using enhanced text-to-speech"""
    try:
        enhanced_speak(text)
    except Exception as e:
        print(f"TTS error: {e}")
        print(f"TTS: {text}")

class CommandParser:
    """Parse explicit commands without guessing an action from fuzzy matches."""
    
    def __init__(self):
        # Command patterns with synonyms and variations
        self.command_patterns = {
    # Cursor movement
            'move_cursor': {
                'patterns': [
                    r'\bmove\s+(left|right|up|down|center)\b',
                    r'\bgo\s+(left|right|up|down|center)\b',
                    r'\bmove\s+(?:the\s+)?(?:cursor|mouse|pointer)\s*(left|right|up|down|center)\b',
                    r'\b(?:cursor|mouse|pointer)\s+(left|right|up|down|center)\b',
                    # Allow bare direction only when it's the whole utterance
                    r'^(left|right|up|down|center)$'
                ],
                'action': 'move_cursor',
                'extract': lambda match: match.group(1) if match.groups() else match.group(0)
            },

            # Move with amount
            'move_cursor_amount': {
                'patterns': [
                    r'\bmove\s+(left|right|up|down)\s+(\d+)\b',
                    r'\bmove\s+(?:the\s+)?(?:cursor|mouse|pointer)\s*(left|right|up|down)\s+(\d+)\b',
                    r'\bgo\s+(left|right|up|down)\s+(\d+)\b',
                    r'\bmove\s+(left|right|up|down)\s+by\s+(\d+)\b'
                ],
                'action': 'move_cursor',
                'extract': lambda match: (match.group(1), int(match.group(2)))
            },
            
            # Mouse clicks
            'click': {
                'patterns': [
                    r'\bclick\b',
                    r'\bleft\s+click\b',
                    r'\bsingle\s+click\b',
                    r'\bpress\s+left\b',
                    r'\bclick\s+(left|right|middle)\b'
                ],
                'action': 'click_mouse',
                'extract': lambda match: match.group(1) if match.groups() else 'left'
            },
            
            'right_click': {
                'patterns': [
                    r'right\s+click',
                    r'secondary\s+click',
                    r'context\s+menu',
                    r'press\s+right'
                ],
                'action': 'click_mouse',
                'extract': lambda match: 'right'
            },
            
            'double_click': {
                'patterns': [
                    r'double\s+click',
                    r'double\s+left\s+click',
                    r'open\s+item'
                ],
                'action': 'click_mouse',
                'extract': lambda match: ('left', True)
            },
            
            # Scrolling
            'scroll': {
                'patterns': [
                    r'\bscroll\s+(up|down|left|right)\b',
                    r'\b(up|down|left|right)\s+scroll\b'
                ],
                'action': 'scroll',
                'extract': lambda match: match.group(1) if match.groups() else match.group(0)
            },

            'scroll_amount': {
                'patterns': [
                    r'\bscroll\s+(up|down|left|right)\s+(\d+)\b',
                    r'\b(up|down|left|right)\s+scroll\s+(\d+)\b'
                ],
                'action': 'scroll',
                'extract': lambda match: (match.group(1), int(match.group(2)))
            },
            
            # Volume control
            'volume_simple': {
                'patterns': [
                    r'\bvolume\s+(up|down|mute|unmute)\b',
                    r'\b(up|down|mute|unmute)\s+volume\b'
                ],
                'action': 'control_volume',
                'extract': lambda match: match.group(1)
            },
            'volume_increase': {
                'patterns': [
                    r'\b(increase|raise|turn\s+up)\s+(?:the\s+)?volume\b',
                    r'\bturn\s+(?:the\s+)?volume\s+up\b'
                ],
                'action': 'control_volume',
                'extract': lambda match: 'up'
            },
            'volume_decrease': {
                'patterns': [
                    r'\b(decrease|lower|turn\s+down)\s+(?:the\s+)?volume\b',
                    r'\bturn\s+(?:the\s+)?volume\s+down\b'
                ],
                'action': 'control_volume',
                'extract': lambda match: 'down'
            },
            'volume_mute': {
                'patterns': [
                    r'\bmute\b',
                    r'\bmute\s+(?:the\s+)?volume\b'
                ],
                'action': 'control_volume',
                'extract': lambda match: 'mute'
            },
            'volume_unmute': {
                'patterns': [
                    r'\bunmute\b',
                    r'\bunmute\s+(?:the\s+)?volume\b'
                ],
                'action': 'control_volume',
                'extract': lambda match: 'unmute'
            },
            'volume_set': {
                'patterns': [
                    r'\bset\s+volume\s+(\d+)\b',
                    r'\bvolume\s+(\d+)\b'
                ],
                'action': 'control_volume',
                'extract': lambda match: f"set {int(match.group(1))}" if int(match.group(1)) <= 100 else None
            },

            # Help
            'help': {
                'patterns': [
                    r'\bhelp\b',
                    r'\bcommands\b',
                    r'\bwhat can you do\b'
                ],
                'action': 'help',
                'extract': lambda match: None
            },
            
            # Application control
            'open_app': {
                'patterns': [
                    r'\bopen\s+([\w\s\.]+)\b',
                    r'\blaunch\s+([\w\s\.]+)\b',
                    r'\bstart\s+([\w\s\.]+)\b',
                    r'\brun\s+([\w\s\.]+)\b'
                ],
                'action': 'open_app',
                'extract': lambda match: match.group(1)
            },
            
            # Website navigation
            'open_website': {
                'patterns': [
                    r'\bopen\s+(?:website\s+)?([a-zA-Z0-9.-]+\.(?:com|org|net|edu|gov))\b',
                    r'\bgo\s+to\s+([a-zA-Z0-9.-]+\.(?:com|org|net|edu|gov))\b',
                    r'\bvisit\s+([a-zA-Z0-9.-]+\.(?:com|org|net|edu|gov))\b',
                    # Name only (mapped): open google, go to github
                    r'\bopen\s+(google|github|youtube|gmail)\b',
                    r'\bgo\s+to\s+(google|github|youtube|gmail)\b'
                ],
                'action': 'open_website',
                'extract': lambda match: match.group(1)
            },
            
            # Text input
            'type_text': {
                'patterns': [
                    r'type\s+(.+)',
                    r'write\s+(.+)',
                    r'enter\s+(.+)'
                ],
                'action': 'type_text',
                'extract': lambda match: match.group(1)
            },
            
            # Key presses
            'press_key': {
                'patterns': [
                    r'press\s+(\w+)',
                    r'hit\s+(\w+)',
                    r'push\s+(\w+)'
                ],
                'action': 'press_key',
                'extract': lambda match: match.group(1)
            },
            
            # Screenshots
            'screenshot': {
                'patterns': [
                    r'\btake\s+(?:(?:a|the)\s+)?screenshot\b',
                    r'\bcapture\s+(?:the\s+)?screen\b',
                    r'\bscreenshot\b'
                ],
                'action': 'take_screenshot',
                'extract': lambda match: None
            },
            
            # System commands
            'system': {
                'patterns': [
                    r'go\s+back',
                    r'go\s+forward',
                    r'refresh',
                    r'reload',
                    r'close\s+tab',
                    r'new\s+tab'
                ],
                'action': 'system_command',
                'extract': lambda match: match.group(0)
            }
        }
    
    def _normalize(self, text: str) -> str:
        """Normalize text by removing filler words and extra spaces"""
        t = text.lower()
        fillers = [
            'please', 'can you', 'could you', 'would you', 'for me', 'now', 'quickly',
            'jarvis', 'hey jarvis', 'hey'
        ]
        for f in fillers:
            t = re.sub(r'\b' + re.escape(f) + r'\b', ' ', t)
        t = re.sub(r'\s+', ' ', t).strip()
        return t

    def parse_command(self, text: str) -> Optional[Tuple[str, any]]:
        """
        Parse natural language command and return action and parameters.
        
        Args:
            text: Natural language command text
            
        Returns:
            Tuple of (action_name, parameters) or None if no match
        """
        # Dictation is data, not command syntax: never normalize its contents.
        # Only consume polite/wake-word prefixes before the explicit verb.
        dictation = re.fullmatch(
            r'(?:(?:please|can\s+you|could\s+you|would\s+you|for\s+me|now|quickly|hey\s+jarvis|jarvis|hey)\s+)*'
            r'(?:type|write|enter)\s+(.+)', text.strip(), re.IGNORECASE | re.DOTALL
        )
        if dictation:
            return ('type_text', dictation.group(1))

        text = self._normalize(text)
        
        # Try exact pattern matching first
        # Specific gestures and explicit distances precede generic patterns.
        priority = ('right_click', 'double_click', 'move_cursor_amount', 'scroll_amount', 'open_website')
        names = list(priority) + [name for name in self.command_patterns if name not in priority]
        for action_name in names:
            config = self.command_patterns[action_name]
            for pattern in config['patterns']:
                match = re.fullmatch(pattern, text, re.IGNORECASE)
                if match:
                    try:
                        params = config['extract'](match)
                        if action_name == 'volume_set' and params is None:
                            return None
                        if action_name == 'open_app' and ('.' in params or params.startswith('website ')):
                            return None
                        return (config['action'], params)
                    except Exception as e:
                        print(f"Error extracting parameters: {e}")
                        return None
        
        return None

class CommandExecutor:
    """Enhanced command executor with intelligent parsing and execution"""
    
    def __init__(self):
        self.parser = CommandParser()
        self.command_history = []
    
    def execute_command(self, text: str) -> bool:
        """
        Execute a voice command.
        
        Args:
            text: Natural language command text
            
        Returns:
            True if command executed successfully, False otherwise
        """
        print(f"Processing command: '{text}'")
        
        # Parse the command
        parsed = self.parser.parse_command(text)
        if not parsed:
            speak("I didn't understand that command. Please try again.")
            return False
        
        action, params = parsed
        print(f"Executing: {action} with params: {params}")
        
        # Execute the command
        try:
            success = self._execute_action(action, params)
            
            # Log command
            self.command_history.append({
                'text': text,
                'action': action,
                'params': params,
                'success': success,
                'timestamp': time.time()
            })
            
            return success
            
        except Exception as e:
            print(f"Error executing command: {e}")
            speak("Sorry, there was an error executing that command.")
            return False
    
    def _execute_action(self, action: str, params: any) -> bool:
        """Execute a specific action with parameters"""
        
        if action == 'move_cursor':
            if isinstance(params, tuple):
                direction, amount = params
            else:
                direction = params
                amount = 100
            return executor.move_cursor(direction, amount)
        
        elif action == 'click_mouse':
            if isinstance(params, tuple):
                button, double = params
            else:
                button = params
                double = False
            return executor.click_mouse(button, double)
        
        elif action == 'scroll':
            return executor.scroll(*params) if isinstance(params, tuple) else executor.scroll(params)
        
        elif action == 'control_volume':
            return executor.control_volume(params)
        
        elif action == 'open_app':
            # Map common aliases to actual app names
            if isinstance(params, str):
                alias = params.strip().lower()
                app_map = {
                    'browser': 'Safari',
                    'internet': 'Safari',
                    'safari': 'Safari',
                    'chrome': 'Google Chrome',
                    'google chrome': 'Google Chrome',
                    'terminal': 'Terminal',
                    'iterm': 'iTerm',
                    'vscode': 'Visual Studio Code',
                    'code': 'Visual Studio Code',
                    'notes': 'Notes',
                    'calendar': 'Calendar'
                }
                params = app_map.get(alias, params)
            return executor.open_app(params)
        
        elif action == 'open_website':
            if not isinstance(params, str) or not params:
                return False
            aliases = {'google': 'google.com', 'github': 'github.com',
                       'youtube': 'youtube.com', 'gmail': 'mail.google.com'}
            return executor.open_website(aliases.get(params, params))
        
        elif action == 'type_text':
            return executor.type_text(params)
        
        elif action == 'press_key':
            return executor.press_key(params)
        
        elif action == 'take_screenshot':
            return executor.take_screenshot(params)
        
        elif action == 'system_command':
            return self._execute_system_command(params)
        
        elif action == 'help':
            # Show help to console and via TTS
            show_help()
            try:
                speak("Here are some things you can say. Check the console for the full list.")
            except Exception:
                pass
            return True
        
        else:
            print(f"Unknown action: {action}")
            return False
    
    def _execute_system_command(self, command: str) -> bool:
        """Execute system-level commands"""
        try:
            shortcuts = {
                'go back': ('alt+left', 'Going back'),
                'go forward': ('alt+right', 'Going forward'),
                'refresh': ('f5', 'Refreshing'),
                'reload': ('f5', 'Refreshing'),
                'close tab': ('ctrl+w', 'Closing tab'),
                'new tab': ('ctrl+t', 'Opening new tab'),
            }
            if sys.platform == 'darwin':
                shortcuts.update({
                    'go back': ('command+[', 'Going back'),
                    'go forward': ('command+]', 'Going forward'),
                    'refresh': ('command+r', 'Refreshing'),
                    'reload': ('command+r', 'Refreshing'),
                    'close tab': ('command+w', 'Closing tab'),
                    'new tab': ('command+t', 'Opening new tab'),
                })
            if command not in shortcuts:
                speak("System command not recognized")
                return False
            key, message = shortcuts[command]
            if not executor.press_key(key):
                return False
            speak(message)
            return True
            
        except Exception as e:
            print(f"Error executing system command: {e}")
            return False
    
    def get_command_history(self) -> List[Dict]:
        """Get command execution history"""
        return self.command_history.copy()
    
    def clear_history(self):
        """Clear command history"""
        self.command_history.clear()

# Global command executor
command_executor = CommandExecutor()

def process_command(text: str) -> bool:
    """
    Process and execute a voice command.
    
    Args:
        text: Natural language command text
        
    Returns:
        True if command executed successfully, False otherwise
    """
    return command_executor.execute_command(text)

def get_available_commands() -> List[str]:
    """Get list of available voice commands for user reference"""
    commands = [
        "Move cursor: 'move left/right/up/down/center' or just 'left', 'right', etc.",
        "Click: 'click', 'right click', 'double click'",
        "Scroll: 'scroll up/down/left/right'",
        "Volume: 'volume up/down/mute/unmute' or 'set volume 50'",
        "Apps: 'open Safari', 'launch Calculator'",
        "Websites: 'open google.com', 'go to github.com'",
        "Text: 'type hello world', 'write some text'",
        "Keys: 'press enter', 'hit space'",
        "Screenshots: 'take screenshot'",
        "System: 'go back', 'refresh', 'new tab'"
    ]
    return commands

def show_help():
    """Display available commands"""
    print("\n=== Available Voice Commands ===")
    print("First say 'hey jarvis' to activate voice control, then:")
    for command in get_available_commands():
        print(f"• {command}")
    print("\nThe system will only listen for commands after you say 'hey jarvis'")
    print("After processing a command, it returns to wake word listening mode.")
