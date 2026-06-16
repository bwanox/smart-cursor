#!/usr/bin/env python3
"""
Test Jarvis with Offline Whisper
Verify that the system is working correctly
"""

import os
import sys

def test_imports():
    """Test if all required modules can be imported"""
    print("🧪 Testing Jarvis System Components")
    print("=" * 40)
    
    tests = [
        ("Offline Whisper STT", "voice_control.offline_whisper_stt", "OfflineWhisperSTT"),
        ("Command Executor", "voice_control.executor", "CommandExecutor"),
        ("Enhanced TTS", "voice_control.tts", "EnhancedTTS"),
        ("Voice Control", "voice_control", "start")
    ]
    
    success_count = 0
    for name, module, class_name in tests:
        try:
            if module == "voice_control":
                # Test the main module
                import voice_control
                print(f"✅ {name}: Imported successfully")
                success_count += 1
            else:
                # Test specific modules
                module_obj = __import__(module, fromlist=[class_name])
                if hasattr(module_obj, class_name):
                    print(f"✅ {name}: {class_name} available")
                    success_count += 1
                else:
                    print(f"❌ {name}: {class_name} not found")
        except ImportError as e:
            print(f"❌ {name}: Import failed - {e}")
        except Exception as e:
            print(f"❌ {name}: Error - {e}")
    
    print(f"\n📊 Import Test Results: {success_count}/{len(tests)} components working")
    return success_count == len(tests)

def test_offline_whisper():
    """Test offline Whisper initialization"""
    print("\n🔧 Testing Offline Whisper Initialization")
    print("=" * 40)
    
    try:
        from voice_control.offline_whisper_stt import OfflineWhisperSTT
        
        # Test with tiny model for speed
        print("🚀 Initializing offline Whisper (tiny model)...")
        stt = OfflineWhisperSTT(model_size="tiny")
        
        # Get model info
        info = stt.get_model_info()
        print(f"✅ Model loaded: {info['model_type']}")
        print(f"📊 Accuracy: {info['accuracy']}")
        print(f"🔒 Offline: {info['is_offline']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Offline Whisper test failed: {e}")
        return False

def test_command_executor():
    """Test command execution"""
    print("\n🎯 Testing Command Execution")
    print("=" * 40)
    
    try:
        from voice_control.executor import CommandExecutor
        
        executor = CommandExecutor()
        
        # Test help command
        print("🧪 Testing help command...")
        result = executor.execute_command("help")
        if result:
            print("✅ Help command working")
        else:
            print("⚠️  Help command returned no result")
        
        # Test available commands (use the function directly)
        try:
            from voice_control.executor import get_available_commands
            commands = get_available_commands()
            print(f"📋 Available commands: {len(commands)} found")
        except ImportError:
            print("📋 Command list function not available")
        
        return True
        
    except Exception as e:
        print(f"❌ Command executor test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🤖 Jarvis System Test Suite")
    print("=" * 50)
    print("Testing offline Whisper voice control system")
    print()
    
    # Test imports
    imports_ok = test_imports()
    
    if not imports_ok:
        print("\n❌ Import tests failed - system not ready")
        print("💡 Run setup first: python setup_offline_whisper.py")
        return
    
    # Test offline Whisper
    whisper_ok = test_offline_whisper()
    
    # Test command executor
    executor_ok = test_command_executor()
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 30)
    print(f"🔧 Imports: {'✅ OK' if imports_ok else '❌ FAILED'}")
    print(f"🚀 Offline Whisper: {'✅ OK' if whisper_ok else '❌ FAILED'}")
    print(f"🎯 Command Executor: {'✅ OK' if executor_ok else '❌ FAILED'}")
    
    if imports_ok and whisper_ok and executor_ok:
        print("\n🎉 All tests passed! Jarvis is ready to use!")
        print("\n💡 Start Jarvis with:")
        print("   python start_jarvis.py")
        print("   or")
        print("   python voice_control.py")
    else:
        print("\n❌ Some tests failed - check the setup")
        print("💡 Run: python setup_offline_whisper.py")

if __name__ == "__main__":
    main()
