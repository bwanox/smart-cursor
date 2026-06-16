#!/usr/bin/env python3
"""
Test script for the new smart voice control system.
This demonstrates the wake word detection behavior.
"""

import time
from voice_control.offline_stt import OfflineSTT

def test_wake_word_detection():
    """Test the wake word detection system"""
    print("=== Testing Smart Voice Control ===")
    print("This test will demonstrate the new wake word behavior.")
    print()
    
    try:
        # Initialize STT
        stt = OfflineSTT(wake_word="hey jarvis")
        print("✅ STT initialized successfully")
        print(f"🎯 Wake word: '{stt.wake_word}'")
        print()
        
        # Test wake word detection
        print("🔇 Testing wake word detection...")
        print("Say 'hey jarvis' to activate the system")
        print("Note: Only 'hey jarvis' will work (not just 'hey')")
        print("Press Ctrl+C to stop the test")
        print()
        
        # Start smart listening
        stt.smart_listen(on_command=test_command_handler)
        
    except KeyboardInterrupt:
        print("\n🛑 Test stopped by user")
    except Exception as e:
        print(f"❌ Test failed: {e}")

def test_command_handler(command: str):
    """Handle test commands"""
    print(f"🎯 Test command received: '{command}'")
    
    # Simulate command processing
    if command.lower() in ['test', 'hello', 'hi']:
        print("✅ Test command processed successfully")
        return True
    elif command.lower() in ['quit', 'exit', 'stop']:
        print("🛑 Test command: stopping test")
        return True
    else:
        print("❓ Unknown test command")
        return False

if __name__ == "__main__":
    test_wake_word_detection()
