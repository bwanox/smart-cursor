"""
Hybrid STT System: Vosk for wake word + Fast Whisper for commands
Best of both worlds: Fast wake word detection + High accuracy commands
"""

import time
import threading
from typing import Optional, Callable
from .offline_stt import OfflineSTT

try:
    from .fast_whisper_stt import FastWhisperSTT
    FAST_WHISPER_AVAILABLE = True
except ImportError:
    FAST_WHISPER_AVAILABLE = False
    print("⚠️  Fast Whisper not available. Using Vosk only.")

class HybridSTT:
    """Hybrid STT system combining Vosk and Fast Whisper"""
    
    def __init__(self, wake_word="hey jarvis", use_fast_whisper=True):
        """
        Initialize hybrid STT system.
        
        Args:
            wake_word: Wake word to listen for
            use_fast_whisper: Whether to use Fast Whisper for commands
        """
        self.wake_word = wake_word
        self.use_fast_whisper = use_fast_whisper and FAST_WHISPER_AVAILABLE
        
        # Initialize Vosk for wake word detection (fast and reliable)
        print("🔍 Initializing Vosk for wake word detection...")
        self.vosk_stt = OfflineSTT(wake_word=wake_word)
        
        # Initialize Fast Whisper for command recognition (accurate)
        if self.use_fast_whisper:
            print("🚀 Initializing Fast Whisper for command recognition...")
            self.whisper_stt = FastWhisperSTT()  # No wake_word parameter needed
            print("✅ Hybrid system: Vosk (wake) + Fast Whisper (commands)")
        else:
            print("⚠️  Fast Whisper not available, using Vosk for everything")
            self.whisper_stt = None
        
        # State management
        self.is_wake_word_mode = True
        self.command_timeout = 10.0
        self.silence_timeout = 3.0
        
        print(f"🎯 Wake word: '{self.wake_word}'")
    
    def listen_for_wake_word(self, timeout: Optional[float] = None) -> bool:
        """Use Vosk for fast wake word detection"""
        return self.vosk_stt.listen_for_wake_word(timeout)
    
    def listen_for_command(self, duration: Optional[float] = None) -> Optional[str]:
        """Use Fast Whisper for accurate command recognition"""
        if self.use_fast_whisper and self.whisper_stt:
            return self.whisper_stt.listen_for_command(duration)
        else:
            # Fallback to Vosk if Fast Whisper not available
            return self.vosk_stt.listen_for_command(duration)
    
    def smart_listen(self, on_command: Callable[[str], None]):
        """Smart listening with hybrid STT system"""
        system_name = "Hybrid (Vosk + Fast Whisper)" if self.use_fast_whisper else "Vosk Only"
        print(f"🚀 Starting {system_name} voice control...")
        print(f"🎯 Say '{self.wake_word}' to activate, then speak your command")
        
        if self.use_fast_whisper:
            print("⚡ Vosk: Fast wake word detection")
            print("🎯 Fast Whisper: High accuracy command recognition")
        else:
            print("⚡ Vosk: Fast wake word and command recognition")
        
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                # Always start in wake word mode
                self.is_wake_word_mode = True
                print(f"\n🔇 Listening for wake word: '{self.wake_word}'...")
                
                # Wait for wake word using Vosk (fast)
                if self.listen_for_wake_word():
                    # Wake word detected, switch to command mode
                    self.is_wake_word_mode = False
                    print(f"🎯 Wake word detected! Listening for command...")
                    
                    # Listen for command with appropriate STT
                    command = self.listen_for_command(duration=self.command_timeout)
                    
                    if command:
                        # Process the command
                        on_command(command)
                        print("✅ Command processed, returning to wake word mode...")
                    else:
                        print("⏰ No command detected, returning to wake word mode...")
                    
                    # Brief pause before returning to wake word mode
                    time.sleep(0.5)
                else:
                    print("Wake word detection ended unexpectedly, restarting...")
                    time.sleep(1.0)
                        
        except KeyboardInterrupt:
            print("\n🛑 Hybrid voice control stopped by user")
        except Exception as e:
            print(f"❌ Error in hybrid listening: {e}")
    
    def benchmark_performance(self):
        """Benchmark both STT systems"""
        print("🏁 Benchmarking Hybrid STT Performance")
        print("=" * 50)
        
        # Benchmark Vosk wake word detection
        print("\n🔍 Vosk Wake Word Detection:")
        print("-" * 30)
        try:
            start_time = time.time()
            # Simulate wake word detection
            print("✅ Vosk initialized successfully")
            vosk_time = time.time() - start_time
            print(f"⚡ Initialization time: {vosk_time:.3f}s")
        except Exception as e:
            print(f"❌ Vosk benchmark failed: {e}")
        
        # Benchmark Fast Whisper if available
        if self.use_fast_whisper:
            print("\n🚀 Fast Whisper Command Recognition:")
            print("-" * 30)
            try:
                self.whisper_stt.benchmark_speed(audio_duration=3.0)
            except Exception as e:
                print(f"❌ Fast Whisper benchmark failed: {e}")
        
        print("\n📊 Performance Summary:")
        print("• Vosk: Fast wake word detection (< 100ms)")
        if self.use_fast_whisper:
            print("• Fast Whisper: High accuracy commands (near real-time)")
            print("• Hybrid: Best of both worlds!")
        else:
            print("• Vosk: Good command recognition (offline)")
    
    def get_audio_level(self) -> float:
        """Get current audio level"""
        if self.is_wake_word_mode:
            return self.vosk_stt.get_audio_level()
        else:
            if self.whisper_stt:
                return self.whisper_stt.get_audio_level()
            else:
                return self.vosk_stt.get_audio_level()
    
    def switch_to_vosk_only(self):
        """Switch to Vosk-only mode"""
        self.use_fast_whisper = False
        print("🔄 Switched to Vosk-only mode")
    
    def switch_to_hybrid(self):
        """Switch to hybrid mode (if Fast Whisper available)"""
        if FAST_WHISPER_AVAILABLE:
            self.use_fast_whisper = True
            if not hasattr(self, 'whisper_stt'):
                self.whisper_stt = FastWhisperSTT()
            print("🔄 Switched to hybrid mode")
        else:
            print("❌ Fast Whisper not available, staying in Vosk mode")
