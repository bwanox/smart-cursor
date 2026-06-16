#!/usr/bin/env python3
"""
Voice Control System with Offline Whisper
High accuracy, completely offline voice recognition
"""

import sys
import os

# Add the voice_control directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'voice_control'))

from voice_control.offline_whisper_stt import OfflineWhisperSTT
from voice_control.executor import CommandExecutor
from voice_control.tts import EnhancedTTS

def handle_command(command: str):
    """Handle voice commands with high accuracy"""
    if not command or command.strip() == "":
        print("❌ No command detected")
        return
    
    print(f"🎯 Processing command: '{command}'")
    
    # Initialize command executor
    executor = CommandExecutor()
    
    try:
        # Execute the command
        result = executor.execute_command(command)
        
        if result:
            print(f"✅ Command executed: {result}")
        else:
            print("❌ Command not recognized or failed")
            
    except Exception as e:
        print(f"❌ Error executing command: {e}")

def start():
    """
    Start listening for voice commands.
    Uses offline Whisper for high accuracy and accent handling.
    """
    try:
        print("🚀 Starting Offline Whisper Voice Control...")
        print("🎯 High accuracy voice recognition - completely offline!")
        print("🔒 No internet required after setup")
        print()
        
        # Initialize offline Whisper STT
        print("🔧 Initializing offline Whisper system...")
        stt = OfflineWhisperSTT(model_size="base")  # Good balance of speed and accuracy
        
        print("\n🎉 System ready!")
        print("🔇 Say 'hey jarvis' to activate voice control")
        print("🎯 Then speak your command clearly")
        print("⚡ High accuracy mode for English and accents")
        print("⏰ After processing, returns to wake word listening")
        print("💡 Type 'help' to see available commands, or 'quit' to exit.")
        print()
        
        # Start voice control
        stt.smart_listen(on_command=handle_command)
        
    except KeyboardInterrupt:
        print("\n🛑 Voice control stopped by user")
    except Exception as e:
        print(f"❌ Error starting voice control: {e}")
        print("💡 Make sure you've run the setup: python setup_offline_whisper.py")

def main():
    """Main entry point"""
    print("🔒 Offline Whisper Voice Control System")
    print("=" * 50)
    print("High accuracy, completely offline voice recognition")
    print("Optimized for M2 MacBook with accent handling")
    print()
    
    try:
        start()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        print("💡 Check the setup and try again")

if __name__ == "__main__":
    main()
