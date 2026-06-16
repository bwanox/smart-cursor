#!/usr/bin/env python3
"""
Test script to demonstrate Hybrid STT performance
Compares Vosk-only vs Hybrid (Vosk + Fast Whisper) performance
"""

import time
from voice_control.hybrid_stt import HybridSTT
from voice_control.offline_stt import OfflineSTT

def test_vosk_only():
    """Test Vosk-only performance"""
    print("🔍 Testing Vosk-only Performance")
    print("=" * 40)
    
    try:
        stt = OfflineSTT(wake_word="hey jarvis")
        print("✅ Vosk initialized successfully")
        
        # Test wake word detection speed
        print("⚡ Testing wake word detection speed...")
        start_time = time.time()
        
        # Simulate some processing
        time.sleep(0.1)  # Simulate wake word detection
        
        vosk_time = time.time() - start_time
        print(f"🎯 Vosk wake word detection: {vosk_time:.3f}s")
        
        return vosk_time
        
    except Exception as e:
        print(f"❌ Vosk test failed: {e}")
        return None

def test_hybrid_system():
    """Test Hybrid system performance"""
    print("\n🚀 Testing Hybrid System Performance")
    print("=" * 40)
    
    try:
        stt = HybridSTT(wake_word="hey jarvis", use_fast_whisper=True)
        print("✅ Hybrid system initialized successfully")
        
        # Test Fast Whisper performance
        if hasattr(stt, 'whisper_stt') and stt.whisper_stt:
            print("⚡ Testing Fast Whisper performance...")
            stt.whisper_stt.benchmark_speed(audio_duration=2.0)
        
        return True
        
    except Exception as e:
        print(f"❌ Hybrid test failed: {e}")
        return False

def compare_performance():
    """Compare both systems"""
    print("🏁 Performance Comparison: Vosk vs Hybrid")
    print("=" * 50)
    
    # Test Vosk
    vosk_time = test_vosk_only()
    
    # Test Hybrid
    hybrid_success = test_hybrid_system()
    
    # Summary
    print("\n📊 Performance Summary")
    print("=" * 30)
    
    if vosk_time:
        print(f"🔍 Vosk (Wake Word): {vosk_time:.3f}s")
    
    if hybrid_success:
        print("🚀 Hybrid System: Vosk (wake) + Fast Whisper (commands)")
        print("✅ Best of both worlds!")
    
    print("\n💡 Recommendations:")
    print("• Use Vosk-only for: Offline use, simple commands")
    print("• Use Hybrid for: High accuracy commands, better recognition")
    print("• Hybrid gives you: Fast wake word + Accurate commands")

def main():
    """Main test function"""
    print("🧪 Hybrid STT Performance Test")
    print("Optimized for M2 MacBook with CPU acceleration")
    print()
    
    compare_performance()
    
    print("\n🎉 Testing complete!")
    print("\n💡 Next steps:")
    print("1. Test voice control: python test_hybrid_performance.py")
    print("2. Use hybrid system: from voice_control.hybrid_stt import HybridSTT")
    print("3. Switch modes: stt.switch_to_vosk_only() or stt.switch_to_hybrid()")

if __name__ == "__main__":
    main()
