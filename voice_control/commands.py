import pyautogui
import platform
import os
import subprocess
import time
import webbrowser
from typing import Dict, Any, Optional
from voice_control.tts import speak

# Configure PyAutoGUI for safety
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1

# Get screen dimensions
screen_width, screen_height = pyautogui.size()

class CommandExecutor:
    """Enhanced command executor with better error handling and more commands"""
    
    def __init__(self):
        self.system = platform.system()
        self.command_history = []
        self.last_position = None
        
        # Store cursor position before moving
        self._store_position()
    
    def _store_position(self):
        """Store current cursor position"""
        try:
            self.last_position = pyautogui.position()
        except Exception:
            self.last_position = (0, 0)
    
    def _restore_position(self):
        """Restore cursor to last stored position"""
        if self.last_position:
            try:
                pyautogui.moveTo(self.last_position[0], self.last_position[1], duration=0.2)
                return True
            except Exception as e:
                print(f"Failed to restore position: {e}")
        return False
    
    def _log_command(self, command: str, success: bool):
        """Log command execution"""
        self.command_history.append({
            'command': command,
            'success': success,
            'timestamp': time.time()
        })
    
    def move_cursor(self, direction: str, amount: int = 100) -> bool:
        """
        Move cursor in specified direction.
        
        Args:
            direction: Direction to move (left, right, up, down, center)
            amount: Distance to move in pixels
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if direction == "center":
                # Move to center of screen
                pyautogui.moveTo(screen_width // 2, screen_height // 2, duration=0.3)
                speak("Moved to center")
                return True
            
            # Store current position
            self._store_position()
            
            if direction == "left":
                pyautogui.moveRel(-amount, 0, duration=0.2)
            elif direction == "right":
                pyautogui.moveRel(amount, 0, duration=0.2)
            elif direction == "up":
                pyautogui.moveRel(0, -amount, duration=0.2)
            elif direction == "down":
                pyautogui.moveRel(0, amount, duration=0.2)
            else:
                print(f"Unknown direction: {direction}")
                return False
            
            speak(f"Moved {direction}")
            return True
            
        except Exception as e:
            print(f"Failed to move cursor: {e}")
            speak("Failed to move cursor")
            return False
    
    def click_mouse(self, button: str = "left", double: bool = False) -> bool:
        """
        Click mouse button.
        
        Args:
            button: Button to click (left, right, middle)
            double: Whether to double-click
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if button not in ("left", "right", "middle"):
                return False
            if double:
                if button == "left":
                    pyautogui.doubleClick()
                elif button == "right":
                    pyautogui.doubleClick(button='right')
                else:
                    pyautogui.doubleClick(button='middle')
                speak(f"Double {button} clicked")
            else:
                if button == "left":
                    pyautogui.click()
                elif button == "right":
                    pyautogui.click(button='right')
                else:
                    pyautogui.click(button='middle')
                speak(f"{button.capitalize()} clicked")
            
            return True
            
        except Exception as e:
            print(f"Failed to click mouse: {e}")
            speak("Failed to click")
            return False
    
    def scroll(self, direction: str, amount: int = 3) -> bool:
        """
        Scroll in specified direction.
        
        Args:
            direction: Direction to scroll (up, down, left, right)
            amount: Number of scroll units
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if direction == "up":
                pyautogui.scroll(amount)
            elif direction == "down":
                pyautogui.scroll(-amount)
            elif direction == "left":
                pyautogui.hscroll(-amount)
            elif direction == "right":
                pyautogui.hscroll(amount)
            else:
                print(f"Unknown scroll direction: {direction}")
                return False
            
            speak(f"Scrolled {direction}")
            return True
            
        except Exception as e:
            print(f"Failed to scroll: {e}")
            speak("Failed to scroll")
            return False
    
    def open_app(self, app_name: str) -> bool:
        """
        Open application by name.
        
        Args:
            app_name: Name of application to open
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.system == "Darwin":  # macOS
                subprocess.Popen(["open", "-a", app_name])
            elif self.system == "Windows":
                os.startfile(f"C:\\Program Files\\{app_name}\\{app_name}.exe")
            else:  # Linux
                subprocess.Popen([app_name])
            
            speak(f"Opening {app_name}")
            return True
            
        except Exception as e:
            print(f"Failed to open {app_name}: {e}")
            speak(f"Failed to open {app_name}")
            return False
    
    def open_website(self, url: str) -> bool:
        """
        Open website in default browser.
        
        Args:
            url: URL to open
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Add https if no protocol specified
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            if not webbrowser.open(url):
                speak("Failed to open website")
                return False
            speak(f"Opening {url}")
            return True
            
        except Exception as e:
            print(f"Failed to open website: {e}")
            speak("Failed to open website")
            return False
    
    def control_volume(self, action: str) -> bool:
        """
        Control system volume.
        
        Args:
            action: Volume action (up, down, mute, unmute, set)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if self.system == "Darwin":  # macOS
                if action == "up":
                    result = os.system("osascript -e 'set volume output volume ((output volume of (get volume settings)) + 10)'")
                    if result != 0:
                        return False
                    speak("Volume increased")
                elif action == "down":
                    result = os.system("osascript -e 'set volume output volume ((output volume of (get volume settings)) - 10)'")
                    if result != 0:
                        return False
                    speak("Volume decreased")
                elif action == "mute":
                    result = os.system("osascript -e 'set volume output muted true'")
                    if result != 0:
                        return False
                    speak("Muted")
                elif action == "unmute":
                    result = os.system("osascript -e 'set volume output muted false'")
                    if result != 0:
                        return False
                    speak("Unmuted")
                elif action.startswith("set"):
                    # Extract volume level (e.g., "set 50" -> 50)
                    try:
                        level = int(action.split()[-1])
                        level = max(0, min(100, level))  # Clamp to 0-100
                        result = os.system(f"osascript -e 'set volume output volume {level}'")
                        if result != 0:
                            return False
                        speak(f"Volume set to {level}")
                    except ValueError:
                        print("Invalid volume level")
                        return False
                else:
                    print(f"Unknown volume action: {action}")
                    return False
            else:
                speak("Volume control not supported on this system")
                return False
            
            return True
            
        except Exception as e:
            print(f"Failed to control volume: {e}")
            speak("Failed to control volume")
            return False
    
    def type_text(self, text: str) -> bool:
        """
        Type text at current cursor position.
        
        Args:
            text: Text to type
        
        Returns:
            True if successful, False otherwise
        """
        try:
            pyautogui.typewrite(text, interval=0.05)
            speak("Typed text")
            return True
            
        except Exception:
            print("Failed to type text")
            speak("Failed to type text")
            return False
    
    def press_key(self, key: str) -> bool:
        """
        Press a key or key combination.
        
        Args:
            key: Key to press (e.g., 'enter', 'space', 'ctrl+c')
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if '+' in key:
                pyautogui.hotkey(*key.split('+'))
            else:
                pyautogui.press(key)
            speak(f"Pressed {key}")
            return True
            
        except Exception as e:
            print(f"Failed to press key: {e}")
            speak("Failed to press key")
            return False
    
    def take_screenshot(self, filename: Optional[str] = None) -> bool:
        """
        Take a screenshot.
        
        Args:
            filename: Optional filename for screenshot
        
        Returns:
            True if successful, False otherwise
        """
        try:
            if not filename:
                filename = f"screenshot_{int(time.time())}.png"
            
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            speak(f"Screenshot saved as {filename}")
            return True
            
        except Exception as e:
            print(f"Failed to take screenshot: {e}")
            speak("Failed to take screenshot")
            return False
    
    def get_command_history(self) -> list:
        """Get command execution history"""
        return self.command_history.copy()
    
    def clear_history(self):
        """Clear command history"""
        self.command_history.clear()

# Global command executor instance
executor = CommandExecutor()

# Legacy functions for backward compatibility
def move_cursor(direction, amount=100):
    return executor.move_cursor(direction, amount)

def click_mouse(button="left"):
    return executor.click_mouse(button)

def open_app(app_name):
    return executor.open_app(app_name)

def control_volume(action):
    return executor.control_volume(action)
