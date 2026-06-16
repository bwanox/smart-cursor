"""
Fast Whisper-based Speech Recognition optimized for M2 MacBooks
Provides high accuracy with optimized performance using CPU acceleration
"""

import faster_whisper
import sounddevice as sd
import queue
import numpy as np
import threading
import time
from typing import Optional, Callable
import platform
import sys

class FastWhisperSTT:
    def __init__(self, model_size="base", device="cpu", compute_type="int8"):
        """
        Initialize fast Whisper STT with M2 optimizations.
        
        Args:
            model_size: "tiny", "base", "small", "medium", "large" (base is good balance)
            device: "cpu" (M2 CPU is very fast), "cuda" (if available)
            compute_type: "int8" (fastest), "float16", "float32"
        """
        try:
            # M2 Mac optimization - use CPU with INT8 for speed
            if platform.system() == "Darwin" and platform.machine() == "arm64":
                print("🖥️  M2 Mac detected - optimizing for ARM64 CPU performance")
                device = "cpu"  # M2 CPU is very fast
                compute_type = "int8"  # Fastest computation type
            
            print(f"🚀 Initializing Fast Whisper with model: {model_size}")
            print(f"🔧 Device: {device}, Compute: {compute_type}")
            
            # Initialize Whisper model with optimizations
            self.model = faster_whisper.WhisperModel(
                model_size_or_path=model_size,
                device=device,
                compute_type=compute_type,
                cpu_threads=8,  # Optimize for M2's 8-core CPU
                num_workers=1,
                download_root=None,  # Use default cache
                local_files_only=False  # Allow downloading
            )
            
            # Audio settings optimized for speed
            self.sample_rate = 16000
            self.chunk_size = 4096  # Smaller chunks for lower latency
            self.channels = 1
            
            # Wake word settings
            self.wake_word = "hey jarvis"
            self.wake_word_timeout = 30.0
            self.command_timeout = 10.0
            self.silence_timeout = 3.0
            
            # State management
            self.is_wake_word_mode = True
            self.audio_queue = queue.Queue()
            
            print("✅ Fast Whisper initialized successfully!")
            print(f"🎯 Wake word: '{self.wake_word}'")
            print(f"⚡ Using {device.upper()} with {compute_type} computation")
            
        except Exception as e:
            print(f"❌ Failed to initialize Fast Whisper: {e}")
            print("💡 Falling back to CPU mode...")
            # Fallback to CPU mode
            try:
                self.model = faster_whisper.WhisperModel(
                    model_size_or_path=model_size,
                    device="cpu",
                    compute_type="int8",
                    cpu_threads=8
                )
                print("✅ Fast Whisper initialized in CPU fallback mode")
            except Exception as e2:
                print(f"❌ CPU fallback also failed: {e2}")
                raise
    
    def _audio_callback(self, indata, frames, time, status):
        """Audio callback optimized for speed"""
        if status:
            print(f"Audio callback status: {status}", file=sys.stderr)
        
        # Convert to float32 for Whisper (faster processing)
        audio_data = indata.astype(np.float32)
        if not self.audio_queue.full():
            self.audio_queue.put(audio_data)
    
    def _detect_wake_word(self, text: str) -> bool:
        """Fast wake word detection"""
        if not text:
            return False
        
        text_lower = text.lower().strip()
        return self.wake_word in text_lower
    
    def _clean_text(self, text: str) -> str:
        """Clean recognized text"""
        if not text:
            return ""
        
        # Remove wake word if present
        text = text.replace(self.wake_word, "").strip()
        text = text.replace("  ", " ").strip()
        return text
    
    def _transcribe_audio(self, audio_data: np.ndarray) -> str:
        """Fast audio transcription using Whisper with optimizations"""
        try:
            # Whisper expects float32 audio
            if audio_data.dtype != np.float32:
                audio_data = audio_data.astype(np.float32)
            
            # Transcribe with speed optimizations
            segments, info = self.model.transcribe(
                audio_data,
                language="en",
                beam_size=1,  # Faster than default
                best_of=1,    # Faster than default
                temperature=0.0,  # Deterministic, faster
                condition_on_previous_text=False,  # Faster
                initial_prompt="hey jarvis",  # Bias towards wake word
                word_timestamps=False,  # Faster without word timing
                vad_filter=True,  # Voice activity detection for speed
                vad_parameters=dict(min_silence_duration_ms=500)  # Optimize silence detection
            )
            
            # Get the transcribed text
            text = " ".join([segment.text for segment in segments])
            return text.strip()
            
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""
    
    def listen_for_wake_word(self, timeout: Optional[float] = None) -> bool:
        """Fast wake word detection using Whisper"""
        print(f"🔇 Listening for wake word: '{self.wake_word}'...")
        
        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                blocksize=self.chunk_size,
                dtype=np.float32,
                channels=self.channels,
                callback=self._audio_callback
            ):
                start_time = time.time()
                audio_buffer = []
                
                while True:
                    try:
                        # Get audio data
                        audio_data = self.audio_queue.get(timeout=0.1)
                        audio_buffer.append(audio_data)
                        
                        # Process in chunks for speed (every ~1 second)
                        if len(audio_buffer) >= 4:
                            # Concatenate audio chunks
                            full_audio = np.concatenate(audio_buffer)
                            
                            # Transcribe
                            text = self._transcribe_audio(full_audio)
                            
                            if text and self._detect_wake_word(text):
                                print(f"🎯 Wake word detected: '{text}'")
                                return True
                            
                            # Keep only recent audio for memory efficiency
                            audio_buffer = audio_buffer[-2:]
                        
                        # Check timeout
                        if timeout and (time.time() - start_time > timeout):
                            return False
                            
                    except queue.Empty:
                        if timeout and (time.time() - start_time > timeout):
                            return False
                        continue
                    except KeyboardInterrupt:
                        print("\nWake word detection interrupted")
                        return False
                        
        except Exception as e:
            print(f"Error in wake word detection: {e}")
            return False
    
    def listen_for_command(self, duration: Optional[float] = None) -> Optional[str]:
        """Fast command recognition using Whisper"""
        print("🎯 Listening for command...")
        
        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                blocksize=self.chunk_size,
                dtype=np.float32,
                channels=self.channels,
                callback=self._audio_callback
            ):
                start_time = time.time()
                last_activity = start_time
                audio_buffer = []
                
                while True:
                    try:
                        # Get audio data
                        audio_data = self.audio_queue.get()
                        audio_buffer.append(audio_data)
                        last_activity = time.time()
                        
                        # Process in chunks for speed (every ~0.75 seconds)
                        if len(audio_buffer) >= 3:
                            # Concatenate audio chunks
                            full_audio = np.concatenate(audio_buffer)
                            
                            # Transcribe
                            text = self._transcribe_audio(full_audio)
                            
                            if text and len(text.strip()) > 0:
                                cleaned_text = self._clean_text(text)
                                if cleaned_text:
                                    print(f"✅ Command recognized: '{cleaned_text}'")
                                    return cleaned_text
                            
                            # Keep only recent audio
                            audio_buffer = audio_buffer[-1:]
                        
                        # Check for silence timeout
                        current_time = time.time()
                        if current_time - last_activity > self.silence_timeout:
                            print("⏰ Silence detected, returning to wake word mode")
                            break
                        
                        # Check duration limit
                        if duration and (current_time - start_time > duration):
                            print(f"⏰ Duration limit reached ({duration}s)")
                            break
                            
                    except KeyboardInterrupt:
                        print("\nCommand listening interrupted")
                        return None
                        
        except Exception as e:
            print(f"Error in command listening: {e}")
            return None
    
    def smart_listen(self, on_command: Callable[[str], None]):
        """Smart listening with Fast Whisper"""
        print("🚀 Starting Fast Whisper voice control...")
        print(f"🎯 Say '{self.wake_word}' to activate, then speak your command")
        print("⚡ Optimized for speed on M2 Mac (CPU acceleration)")
        print("Press Ctrl+C to stop")
        
        try:
            while True:
                # Always start in wake word mode
                self.is_wake_word_mode = True
                print(f"\n🔇 Listening for wake word: '{self.wake_word}'...")
                
                # Wait for wake word
                if self.listen_for_wake_word():
                    # Wake word detected, switch to command mode
                    self.is_wake_word_mode = False
                    print(f"🎯 Wake word detected! Listening for command...")
                    
                    # Listen for command with timeout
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
            print("\n🛑 Fast Whisper voice control stopped by user")
        except Exception as e:
            print(f"❌ Error in smart listening: {e}")
    
    def get_audio_level(self) -> float:
        """Get current audio level for visualization"""
        try:
            if not self.audio_queue.empty():
                audio_data = self.audio_queue.get_nowait()
                rms = np.sqrt(np.mean(audio_data.astype(np.float32) ** 2))
                return rms
        except:
            pass
        return 0.0
    
    def benchmark_speed(self, audio_duration: float = 5.0):
        """Benchmark transcription speed"""
        print(f"🏁 Benchmarking transcription speed for {audio_duration}s audio...")
        
        # Generate test audio
        sample_rate = 16000
        samples = int(audio_duration * sample_rate)
        test_audio = np.random.randn(samples).astype(np.float32)
        
        # Measure transcription time
        start_time = time.time()
        text = self._transcribe_audio(test_audio)
        end_time = time.time()
        
        transcription_time = end_time - start_time
        real_time_factor = transcription_time / audio_duration
        
        print(f"⏱️  Audio duration: {audio_duration:.1f}s")
        print(f"⚡ Transcription time: {transcription_time:.2f}s")
        print(f"🚀 Real-time factor: {real_time_factor:.2f}x")
        print(f"📝 Transcribed text: '{text}'")
        
        if real_time_factor < 1.0:
            print("🎉 Faster than real-time! Excellent performance.")
        elif real_time_factor < 2.0:
            print("👍 Good performance, near real-time.")
        else:
            print("⚠️  Performance could be improved. Consider smaller model or CPU optimization.")
    
    def get_model_info(self) -> dict:
        """Get information about the current model"""
        try:
            return {
                'model_size': getattr(self.model, 'model_size', 'unknown'),
                'device': getattr(self.model, 'device', 'unknown'),
                'compute_type': getattr(self.model, 'compute_type', 'unknown'),
                'cpu_threads': getattr(self.model, 'cpu_threads', 'unknown')
            }
        except:
            return {'error': 'Could not retrieve model info'}
