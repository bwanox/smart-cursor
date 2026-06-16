#!/usr/bin/env python3
"""
Jarvis Voice Control Launcher
Start Jarvis with high-accuracy offline voice recognition
"""

import os
import sys

def main():
    """Launch Jarvis voice control"""
    print("🤖 Jarvis Voice Control System")
    print("=" * 40)
    print("🔒 Offline Whisper - High Accuracy")
    print("🎯 Say 'hey jarvis' to activate")
    print()
    
    # Check if we're in the right directory
    if not os.path.exists("voice_control"):
        print("❌ Error: voice_control directory not found")
        print("💡 Make sure you're in the smart-cursor directory")
        return
    
    # Check if offline Whisper is available
    try:
        from voice_control.offline_whisper_stt import OfflineWhisperSTT
        print("✅ Offline Whisper system available")
    except ImportError as e:
        print(f"❌ Offline Whisper not available: {e}")
        print("💡 Run setup first: python setup_offline_whisper.py")
        return
    
    # Start voice control
    try:
        from voice_control import start
        print("🚀 Starting Jarvis...")
        start()
    except Exception as e:
        print(f"❌ Failed to start Jarvis: {e}")
        print("💡 Check the setup and try again")

if __name__ == "__main__":
    main()
