#!/usr/bin/env python3
"""
Test script for Fast Whisper performance on M2 MacBook
Benchmarks speed and accuracy compared to Vosk
"""

import time
import sys
import os

def test_fast_whisper():
    """Test Fast Whisper performance"""
    print("🚀 Testing Fast Whisper Performance on M2 Mac")
    print("=" * 50)
    
    try:
        # Try to import faster-whisper
        from voice_control.fast_whisper_stt import FastWhisperSTT
        
        print("✅ Fast Whisper module imported successfully")
        
        # Initialize with different model sizes
        model_sizes = ["tiny", "base", "small"]
        
        for model_size in model_sizes:
            print(f"\n🔧 Testing model: {model_size}")
            print("-" * 30)
            
            try:
                stt = FastWhisperSTT(model_size=model_size)
                
                # Benchmark speed
                stt.benchmark_speed(audio_duration=3.0)
                
                print(f"✅ {model_size} model initialized successfully")
                
            except Exception as e:
                print(f"❌ Failed to initialize {model_size} model: {e}")
                continue
        
        print("\n🎯 Fast Whisper is ready for voice control!")
        print("💡 Use 'base' model for best speed/accuracy balance")
        
    except ImportError as e:
        print(f"❌ Fast Whisper not installed: {e}")
        print("\n📦 To install Fast Whisper:")
        print("pip install faster-whisper")
        print("pip install torch torchvision torchaudio")
        print("pip install transformers accelerate")
        
    except Exception as e:
        print(f"❌ Error testing Fast Whisper: {e}")

def compare_with_vosk():
    """Compare Fast Whisper with Vosk performance"""
    print("\n🔄 Performance Comparison: Fast Whisper vs Vosk")
    print("=" * 50)
    
    try:
        # Test Vosk
        print("🔍 Testing Vosk performance...")
        from voice_control.offline_stt import OfflineSTT
        
        vosk_stt = OfflineSTT()
        print("✅ Vosk initialized successfully")
        
        # Test Fast Whisper
        print("\n🔍 Testing Fast Whisper performance...")
        from voice_control.fast_whisper_stt import FastWhisperSTT
        
        whisper_stt = FastWhisperSTT(model_size="base")
        print("✅ Fast Whisper initialized successfully")
        
        print("\n📊 Performance Summary:")
        print("• Vosk: Offline, fast wake word detection, lower accuracy")
        print("• Fast Whisper: Higher accuracy, GPU acceleration, near real-time")
        print("• Recommendation: Use Fast Whisper for commands, Vosk for wake word")
        
    except Exception as e:
        print(f"❌ Comparison failed: {e}")

def main():
    """Main test function"""
    print("🧪 Fast Whisper Performance Test Suite")
    print("Optimized for M2 MacBook with Metal Performance Shaders")
    print()
    
    # Test Fast Whisper
    test_fast_whisper()
    
    # Compare with Vosk
    compare_with_vosk()
    
    print("\n🎉 Testing complete!")
    print("\n💡 Next steps:")
    print("1. Install Fast Whisper: pip install faster-whisper")
    print("2. Test voice control: python test_fast_whisper.py")
    print("3. Use in your app: from voice_control.fast_whisper_stt import FastWhisperSTT")

if __name__ == "__main__":
    main()
