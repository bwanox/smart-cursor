#!/usr/bin/env python3
"""
Test script for the voice control system.
Run this to verify all components are working correctly.
"""

import sys
import os

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    
    try:
        from voice_control.offline_stt import OfflineSTT
        print("✓ OfflineSTT imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import OfflineSTT: {e}")
        return False
    
    try:
        from voice_control.executor import process_command, speak
        print("✓ Executor imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import executor: {e}")
        return False
    
    try:
        from voice_control.commands import executor as cmd_executor
        print("✓ Commands imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import commands: {e}")
        return False
    
    try:
        from voice_control.config import VoiceControlConfig
        print("✓ Config imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import config: {e}")
        return False
    
    return True

def test_config():
    """Test configuration system"""
    print("\nTesting configuration...")
    
    try:
        from voice_control.config import VoiceControlConfig
        
        config = VoiceControlConfig()
        print("✓ Configuration created successfully")
        
        # Test validation
        if config.validate():
            print("✓ Configuration validation passed")
        else:
            print("✗ Configuration validation failed")
            return False
        
        # Test save/load
        test_file = "test_config.json"
        if config.save_to_file(test_file):
            print("✓ Configuration saved successfully")
            
            # Load and verify
            new_config = VoiceControlConfig()
            if new_config.load_from_file(test_file):
                print("✓ Configuration loaded successfully")
            else:
                print("✗ Configuration loading failed")
                return False
            
            # Clean up
            try:
                os.remove(test_file)
                print("✓ Test file cleaned up")
            except:
                pass
        else:
            print("✗ Configuration saving failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False

def test_command_parsing():
    """Test command parsing system"""
    print("\nTesting command parsing...")
    
    try:
        from voice_control.executor import CommandParser
        
        parser = CommandParser()
        print("✓ CommandParser created successfully")
        
        # Test some basic commands
        test_commands = [
            ("move left", "move_cursor"),
            ("click", "click_mouse"),
            ("volume up", "control_volume"),
            ("open Safari", "open_app"),
            ("take screenshot", "take_screenshot")
        ]
        
        for command, expected_action in test_commands:
            result = parser.parse_command(command)
            if result and result[0] == expected_action:
                print(f"✓ Parsed '{command}' -> {result[0]}")
            else:
                print(f"✗ Failed to parse '{command}' (got {result})")
                return False
        
        return True
        
    except Exception as e:
        print(f"✗ Command parsing test failed: {e}")
        return False

def test_basic_commands():
    """Test basic command execution (without actual actions)"""
    print("\nTesting basic command execution...")
    
    try:
        from voice_control.executor import process_command
        
        # Test with a simple command that should be recognized
        result = process_command("help")
        if result:
            print("✓ Help command processed successfully")
        else:
            print("✗ Help command failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"✗ Basic command test failed: {e}")
        return False

def test_tts():
    """Test text-to-speech system"""
    print("\nTesting text-to-speech...")
    
    try:
        from voice_control.executor import speak
        
        # Test TTS (this will actually speak)
        print("Testing TTS - you should hear 'Hello, voice control is working'")
        speak("Hello, voice control is working")
        print("✓ TTS test completed")
        
        return True
        
    except Exception as e:
        print(f"✗ TTS test failed: {e}")
        return False

def test_requirements():
    """Check if required packages are installed"""
    print("\nChecking required packages...")
    
    required_packages = [
        'vosk',
        'sounddevice',
        'pyttsx3',
        'pyautogui',
        'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✓ {package} is installed")
        except ImportError:
            print(f"✗ {package} is missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\nMissing packages: {', '.join(missing_packages)}")
        print("Install them with: pip install " + " ".join(missing_packages))
        return False
    
    return True

def main():
    """Run all tests"""
    print("=== Voice Control System Test ===\n")
    
    tests = [
        ("Package Requirements", test_requirements),
        ("Module Imports", test_imports),
        ("Configuration", test_config),
        ("Command Parsing", test_command_parsing),
        ("Basic Commands", test_basic_commands),
        ("Text-to-Speech", test_tts)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Running: {test_name}")
        print('='*50)
        
        try:
            if test_func():
                passed += 1
                print(f"✓ {test_name} PASSED")
            else:
                print(f"✗ {test_name} FAILED")
        except Exception as e:
            print(f"✗ {test_name} ERROR: {e}")
    
    print(f"\n{'='*50}")
    print(f"Test Results: {passed}/{total} tests passed")
    print('='*50)
    
    if passed == total:
        print("🎉 All tests passed! Voice control system is ready to use.")
        print("\nNext steps:")
        print("1. Download a Vosk model to the 'model/' directory")
        print("2. Run: python voice_control.py interactive")
        print("3. Test voice commands: python voice_control.py")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("\nCommon solutions:")
        print("- Install missing packages: pip install -r requirements.txt")
        print("- Download Vosk model from: https://alphacephei.com/vosk/models")
        print("- Check microphone permissions")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
