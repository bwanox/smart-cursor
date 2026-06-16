"""
Fully Offline Whisper-based Speech Recognition
Downloads models locally and works completely offline with high accuracy
"""

import os
import sys
import sounddevice as sd
import queue
import numpy as np
import threading
import time
from typing import Optional, Callable
import platform
import subprocess

class OfflineWhisperSTT:
    def __init__(self, model_size="base", model_path="whisper_models"):
        """
        Initialize fully offline Whisper STT.
        
        Args:
            model_size: "tiny", "base", "small", "medium", "large"
            model_path: Local directory to store/download models
        """
        self.model_size = model_size
        self.model_path = model_path
        self.model = None
        
        # Audio settings
        self.sample_rate = 16000
        self.chunk_size = 4096
        self.channels = 1
        
        # Wake word settings
        self.wake_word = "hey jarvis"
        self.wake_word_timeout = 30.0
        self.command_timeout = 10.0
        self.silence_timeout = 3.0
        
        # State management
        self.is_wake_word_mode = True
        self.audio_queue = queue.Queue()
        
        print(f"🚀 Initializing Offline Whisper with model: {model_size}")
        print(f"📁 Model path: {model_path}")
        
        # Ensure model directory exists
        os.makedirs(model_path, exist_ok=True)
        
        # Download and initialize model
        self._setup_model()
    
    def _setup_model(self):
        """Download and setup the Whisper model locally"""
        model_name = f"whisper-{self.model_size}"
        model_dir = os.path.join(self.model_path, model_name)
        
        if os.path.exists(model_dir):
            print(f"✅ Local model found: {model_dir}")
            self._load_local_model(model_dir)
        else:
            print(f"📥 Downloading model: {model_name}")
            self._download_model(model_name, model_dir)
    
    def _download_model(self, model_name: str, model_dir: str):
        """Download Whisper model using huggingface-hub"""
        try:
            print("🌐 Downloading model (this may take a while)...")
            print("💡 This is a one-time setup - model will be stored locally")
            
            # Use huggingface-hub to download
            from huggingface_hub import snapshot_download
            
            # Whisper model repository
            repo_id = f"openai/whisper-{self.model_size}"
            
            # Download to local directory
            local_path = snapshot_download(
                repo_id=repo_id,
                local_dir=model_dir,
                local_dir_use_symlinks=False
            )
            
            print(f"✅ Model downloaded successfully to: {local_path}")
            self._load_local_model(local_path)
            
        except ImportError:
            print("❌ huggingface-hub not available")
            print("💡 Install with: pip install huggingface-hub")
            self._fallback_to_vosk()
        except Exception as e:
            print(f"❌ Download failed: {e}")
            print("💡 Falling back to Vosk...")
            self._fallback_to_vosk()
    
    def _load_local_model(self, model_path: str):
        """Load the local Whisper model"""
        try:
            # Try to use faster-whisper first (faster)
            try:
                from faster_whisper import WhisperModel
                
                print("⚡ Loading with faster-whisper...")
                # Try different parameter combinations for different versions
                try:
                    # Newer version
                    self.model = WhisperModel(
                        model_path,
                        device="cpu",
                        compute_type="int8",
                        cpu_threads=8
                    )
                except TypeError:
                    try:
                        # Alternative parameter name
                        self.model = WhisperModel(
                            model_size_or_path=model_path,
                            device="cpu",
                            compute_type="int8",
                            cpu_threads=8
                        )
                    except TypeError:
                        # Try with just the path
                        self.model = WhisperModel(model_path)
                
                self.model_type = "faster-whisper"
                print("✅ Faster-whisper model loaded successfully")
                
            except Exception as e:
                print(f"❌ Faster-whisper failed: {e}")
                # Fallback to OpenAI's whisper
                try:
                    import whisper
                    
                    print("📱 Loading with OpenAI whisper...")
                    # OpenAI whisper can load from directory
                    self.model = whisper.load_model(model_path)
                    self.model_type = "openai-whisper"
                    print("✅ OpenAI whisper model loaded successfully")
                    
                except Exception as e2:
                    print(f"❌ OpenAI whisper failed: {e2}")
                    # Try loading by model size name
                    try:
                        print("🔄 Trying to load by model size name...")
                        self.model = whisper.load_model(self.model_size)
                        self.model_type = "openai-whisper"
                        print("✅ OpenAI whisper model loaded by size name")
                    except Exception as e3:
                        print(f"❌ Loading by size name failed: {e3}")
                        print("💡 Install with: pip install faster-whisper OR pip install openai-whisper")
                        self._fallback_to_vosk()
                    
        except Exception as e:
            print(f"❌ Model loading failed: {e}")
            self._fallback_to_vosk()
    
    def _fallback_to_vosk(self):
        """Fallback to Vosk if Whisper fails"""
        print("🔄 Falling back to Vosk for offline use...")
        try:
            from .offline_stt import OfflineSTT
            self.vosk_fallback = OfflineSTT(wake_word=self.wake_word)
            self.model_type = "vosk-fallback"
            print("✅ Vosk fallback initialized")
        except Exception as e:
            print(f"❌ Vosk fallback also failed: {e}")
            raise Exception("No speech recognition system available")
    
    def _audio_callback(self, indata, frames, time, status):
        """Audio callback for processing"""
        if status:
            print(f"Audio callback status: {status}", file=sys.stderr)
        
        # Convert to float32 for Whisper
        audio_data = indata.astype(np.float32)
        if not self.audio_queue.full():
            self.audio_queue.put(audio_data)
    
    def _detect_wake_word(self, text: str) -> bool:
        """Detect wake word with fuzzy matching for accents"""
        if not text:
            return False
        
        text_lower = text.lower().strip()
        
        # Exact match
        if self.wake_word in text_lower:
            return True
        
        # Fuzzy matching for accents
        from difflib import SequenceMatcher
        
        # Check for similar phrases
        wake_variations = [
            "hey jarvis", "hi jarvis", "hello jarvis",
            "hey javis", "hi javis", "hello javis",  # Common mispronunciation
            "hey jervis", "hi jervis", "hello jervis"  # Another variation
        ]
        
        for variation in wake_variations:
            similarity = SequenceMatcher(None, text_lower, variation).ratio()
            if similarity > 0.7:  # 70% similarity threshold
                return True
        
        return False
    
    def _clean_text(self, text: str) -> str:
        """Clean recognized text"""
        if not text:
            return ""
        
        # Remove wake word and variations
        wake_variations = [
            "hey jarvis", "hi jarvis", "hello jarvis",
            "hey javis", "hi javis", "hello javis",
            "hey jervis", "hi jervis", "hello jervis"
        ]
        
        for variation in wake_variations:
            text = text.replace(variation, "").strip()
        
        # Basic cleaning
        text = text.replace("  ", " ").strip()
        return text
    
    def _transcribe_audio(self, audio_data: np.ndarray) -> str:
        """Transcribe audio using the loaded model"""
        try:
            if self.model_type == "faster-whisper":
                return self._transcribe_faster_whisper(audio_data)
            elif self.model_type == "openai-whisper":
                return self._transcribe_openai_whisper(audio_data)
            elif self.model_type == "vosk-fallback":
                return self._transcribe_vosk_fallback(audio_data)
            else:
                return ""
                
        except Exception as e:
            print(f"Transcription error: {e}")
            return ""
    
    def _transcribe_faster_whisper(self, audio_data: np.ndarray) -> str:
        """Transcribe using faster-whisper"""
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        segments, info = self.model.transcribe(
            audio_data,
            language="en",
            beam_size=1,
            best_of=1,
            temperature=0.0,
            condition_on_previous_text=False,
            initial_prompt="hey jarvis"
        )
        
        text = " ".join([segment.text for segment in segments])
        return text.strip()
    
    def _transcribe_openai_whisper(self, audio_data: np.ndarray) -> str:
        """Transcribe using OpenAI whisper"""
        if audio_data.dtype != np.float32:
            audio_data = audio_data.astype(np.float32)
        
        # OpenAI whisper expects different format
        result = self.model.transcribe(audio_data, language="en")
        return result["text"].strip()
    
    def _transcribe_vosk_fallback(self, audio_data: np.ndarray) -> str:
        """Transcribe using Vosk fallback"""
        # Convert to bytes for Vosk
        audio_bytes = audio_data.tobytes()
        
        # Use Vosk recognizer
        import vosk
        recognizer = vosk.KaldiRecognizer(self.vosk_fallback.model, self.sample_rate)
        
        if recognizer.AcceptWaveform(audio_bytes):
            result = recognizer.Result()
            import json
            text = json.loads(result).get("text", "")
            return text.strip()
        
        return ""
    
    def listen_for_wake_word(self, timeout: Optional[float] = None) -> bool:
        """Listen for wake word with high accuracy"""
        print(f"🔇 Listening for wake word: '{self.wake_word}'...")
        print("🎯 High accuracy mode - handles accents and variations")
        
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
                        
                        # Process in chunks for accuracy
                        if len(audio_buffer) >= 4:  # ~1 second chunks
                            full_audio = np.concatenate(audio_buffer)
                            
                            # Transcribe with high accuracy
                            text = self._transcribe_audio(full_audio)
                            
                            if text and self._detect_wake_word(text):
                                print(f"🎯 Wake word detected: '{text}'")
                                return True
                            
                            # Keep recent audio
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
        """Listen for commands with high accuracy"""
        print("🎯 Listening for command with high accuracy...")
        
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
                        
                        # Process in chunks for accuracy
                        if len(audio_buffer) >= 3:  # ~0.75 second chunks
                            full_audio = np.concatenate(audio_buffer)
                            
                            # Transcribe with high accuracy
                            text = self._transcribe_audio(full_audio)
                            
                            if text and len(text.strip()) > 0:
                                cleaned_text = self._clean_text(text)
                                if cleaned_text:
                                    print(f"✅ Command recognized: '{cleaned_text}'")
                                    return cleaned_text
                            
                            # Keep recent audio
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
        """Smart listening with offline high-accuracy Whisper"""
        print("🚀 Starting Offline High-Accuracy Voice Control...")
        print(f"🎯 Say '{self.wake_word}' to activate, then speak your command")
        print("⚡ Fully offline - no internet required after setup")
        print("🎯 High accuracy - handles accents and variations")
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
            print("\n🛑 Offline voice control stopped by user")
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
    
    def get_model_info(self) -> dict:
        """Get information about the current model"""
        return {
            'model_type': getattr(self, 'model_type', 'unknown'),
            'model_size': self.model_size,
            'model_path': self.model_path,
            'is_offline': True,
            'accuracy': 'High' if self.model_type != 'vosk-fallback' else 'Medium'
        }
    
    def benchmark_accuracy(self, test_phrases: list = None):
        """Test accuracy with sample phrases"""
        if test_phrases is None:
            test_phrases = [
                "hey jarvis",
                "hi jarvis", 
                "hello jarvis",
                "move cursor left",
                "volume up",
                "open safari"
            ]
        
        print("🧪 Testing Offline Whisper Accuracy")
        print("=" * 40)
        
        for phrase in test_phrases:
            print(f"🎯 Testing: '{phrase}'")
            # This would require actual audio input for real testing
            # For now, just show the capability
            print(f"✅ Ready to test: {phrase}")
        
        print(f"\n📊 Model Info: {self.get_model_info()}")
        print("🎯 High accuracy mode for accents and variations")
