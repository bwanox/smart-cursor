import vosk
import sys
import sounddevice as sd
import queue
import json
import numpy as np
import threading
import time
from typing import Optional, Callable
from difflib import SequenceMatcher

class OfflineSTT:
    def __init__(self, model_path="model", wake_word="hey jarvis"):
        """
        Initialize offline speech-to-text with wake word detection.
        
        Args:
            model_path: Path to Vosk model
            wake_word: Wake word to listen for (default: "hey jarvis")
        """
        try:
            self.model = vosk.Model(model_path)
            self.wake_word = wake_word.lower()
            self.is_listening = False
            self.audio_queue = queue.Queue()
            self.callback_lock = threading.Lock()
            
            # Audio settings
            self.sample_rate = 16000
            # Smaller chunk for lower latency on wake word
            self.chunk_size = 4000
            self.channels = 1
            
            # Wake word matching sensitivity (0-1, higher = stricter)
            self.wake_similarity_threshold = 0.7
            
            # State management
            self.is_wake_word_mode = True
            self.command_timeout = 10.0  # seconds to listen for command after wake word
            self.silence_timeout = 3.0   # seconds of silence before stopping command listening
            
            print(f"Offline STT initialized with wake word: '{self.wake_word}'")
            print("System is now listening for wake word only...")
        except Exception as e:
            print(f"Failed to initialize Vosk model: {e}")
            print("Please ensure you have downloaded a Vosk model to the 'model' directory")
            raise
    
    def _audio_callback(self, indata, frames, time, status):
        """Audio callback that puts microphone data into queue"""
        if status:
            print(f"Audio callback status: {status}", file=sys.stderr)
        
        # Convert to bytes and add to queue
        audio_data = bytes(indata)
        if not self.audio_queue.full():
            self.audio_queue.put(audio_data)
    
    def _detect_wake_word(self, text: str) -> bool:
        """Check if wake word is present in recognized text"""
        if not text:
            return False
        
        text_lower = text.lower().strip()
        # Exact or substring match first
        if self.wake_word in text_lower:
            return True
        
        # Token-based check (both words present in any order)
        ww_tokens = self.wake_word.split()
        if all(token in text_lower for token in ww_tokens):
            return True
        
        # Fuzzy similarity check to handle ASR variations
        similarity = SequenceMatcher(None, text_lower, self.wake_word).ratio()
        return similarity >= self.wake_similarity_threshold
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize recognized text"""
        if not text:
            return ""
        
        # Remove wake word if present
        text = text.replace(self.wake_word, "").strip()
        
        # Basic text cleaning
        text = text.replace("  ", " ")  # Remove double spaces
        text = text.strip()
        
        return text
    
    def listen_for_wake_word(self, timeout: Optional[float] = None) -> bool:
        """
        Listen for wake word and return True when detected.
        
        Args:
            timeout: Maximum time to listen in seconds (None for infinite)
        
        Returns:
            True if wake word detected, False otherwise
        """
        print(f"Listening for wake word: '{self.wake_word}'...")
        
        try:
            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=self.chunk_size,
                dtype='int16',
                channels=self.channels,
                callback=self._audio_callback
            ):
                # Bias recognizer towards wake word phrases (only "hey jarvis")
                try:
                    tokens = self.wake_word.split()
                    last_token = tokens[-1] if tokens else ""
                    phrase_list = list({
                        self.wake_word,  # Only "hey jarvis"
                        last_token,      # "jarvis" as fallback
                    })
                    bias = json.dumps(phrase_list)
                    rec = vosk.KaldiRecognizer(self.model, self.sample_rate, bias)
                except TypeError:
                    # Older vosk versions may not support phrase list; fallback
                    rec = vosk.KaldiRecognizer(self.model, self.sample_rate)
                start_time = time.time()
                
                while True:
                    try:
                        # Get audio data with timeout
                        if timeout:
                            try:
                                audio_data = self.audio_queue.get(timeout=0.1)
                            except queue.Empty:
                                if time.time() - start_time > timeout:
                                    return False
                                continue
                        else:
                            audio_data = self.audio_queue.get()
                        
                        # Process audio
                        detected = False
                        if rec.AcceptWaveform(audio_data):
                            result = json.loads(rec.Result())
                            text = result.get("text", "")
                            if self._detect_wake_word(text):
                                print(f"Wake word detected: '{text}'")
                                return True
                        else:
                            # Check partials for quicker wake detection
                            partial = json.loads(rec.PartialResult()).get("partial", "")
                            if self._detect_wake_word(partial):
                                print(f"Wake word detected (partial): '{partial}'")
                                return True
                        
                        # Check timeout
                        if timeout and (time.time() - start_time > timeout):
                            return False
                            
                    except KeyboardInterrupt:
                        print("\nWake word detection interrupted")
                        return False
                        
        except Exception as e:
            print(f"Error in wake word detection: {e}")
            return False
    
    def listen_for_command(self, duration: Optional[float] = None) -> Optional[str]:
        """
        Listen for voice commands after wake word detection.
        
        Args:
            duration: Maximum time to listen in seconds (None for infinite)
        
        Returns:
            Recognized command text or None if interrupted or timeout
        """
        print("Listening for command...")
        
        try:
            with sd.RawInputStream(
                samplerate=self.sample_rate,
                blocksize=8000,  # slightly larger for command capture
                dtype='int16',
                channels=self.channels,
                callback=self._audio_callback
            ):
                rec = vosk.KaldiRecognizer(self.model, self.sample_rate)
                start_time = time.time()
                last_activity = start_time
                
                while True:
                    try:
                        # Get audio data
                        audio_data = self.audio_queue.get()
                        last_activity = time.time()
                        
                        # Process audio
                        if rec.AcceptWaveform(audio_data):
                            result = json.loads(rec.Result())
                            text = result.get("text", "")
                            
                            if text and len(text.strip()) > 0:
                                cleaned_text = self._clean_text(text)
                                if cleaned_text:
                                    print(f"Command recognized: '{cleaned_text}'")
                                    return cleaned_text
                        else:
                            # Update activity if there is partial speech
                            partial = json.loads(rec.PartialResult()).get("partial", "")
                            if partial:
                                last_activity = time.time()
                        
                        # Check for silence timeout (stop listening after silence)
                        current_time = time.time()
                        if current_time - last_activity > self.silence_timeout:
                            print("Silence detected, returning to wake word mode")
                            break
                        
                        # Check duration limit
                        if duration and (current_time - start_time > duration):
                            print(f"Duration limit reached ({duration}s)")
                            break
                            
                    except KeyboardInterrupt:
                        print("\nCommand listening interrupted")
                        return None
                        
        except Exception as e:
            print(f"Error in command listening: {e}")
            return None
    
    def smart_listen(self, on_command: Callable[[str], None]):
        """
        Smart listening that only processes commands after wake word detection.
        
        Args:
            on_command: Callback function to handle recognized commands
        """
        print("Starting smart voice control...")
        print(f"Say '{self.wake_word}' to activate, then speak your command")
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
                    # This shouldn't happen in normal operation, but just in case
                    print("Wake word detection ended unexpectedly, restarting...")
                    time.sleep(1.0)
                        
        except KeyboardInterrupt:
            print("\n🛑 Smart voice control stopped by user")
        except Exception as e:
            print(f"❌ Error in smart listening: {e}")
    
    def continuous_listen(self, on_command: Callable[[str], None]):
        """
        Legacy continuous listening method - now redirects to smart_listen.
        """
        print("Note: Using smart listening mode instead of continuous mode")
        self.smart_listen(on_command)
    
    def get_audio_level(self) -> float:
        """Get current audio level for visualization"""
        try:
            if not self.audio_queue.empty():
                audio_data = self.audio_queue.get_nowait()
                # Convert bytes to numpy array and calculate RMS
                audio_array = np.frombuffer(audio_data, dtype=np.int16)
                rms = np.sqrt(np.mean(audio_array.astype(np.float32) ** 2))
                return rms / 32768.0  # Normalize to 0-1
        except:
            pass
        return 0.0
