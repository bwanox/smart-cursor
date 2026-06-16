#!/usr/bin/env python3
"""
Test script for Offline Whisper Voice Recognition
"""

from voice_control.offline_whisper_stt import OfflineWhisperSTT

def test_offline_whisper():
    """Test the offline Whisper system"""
    print("🧪 Testing Offline Whisper System")
    print("=" * 40)
    
    try:
        # Initialize with tiny model for testing
        stt = OfflineWhisperSTT(model_size="tiny")
        
        print("✅ Offline Whisper initialized successfully!")
        print(f"📊 Model Info: {stt.get_model_info()}")
        
        # Test accuracy
        stt.benchmark_accuracy()
        
        print("\n🎉 Offline Whisper is ready!")
        print("💡 Use stt.smart_listen(on_command=handle_command) to start voice control")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        print("💡 Check the setup and try again")

if __name__ == "__main__":
    test_offline_whisper()
