"""
Enhanced Text-to-Speech module for natural voice output
"""

import pyttsx3
import platform
import time
from typing import Optional, List

class EnhancedTTS:
    """Enhanced TTS engine with better voice quality and natural speech"""
    
    def __init__(self):
        self.engine = None
        self.current_voice = None
        self.available_voices = []
        self._initialize_engine()
    
    def _initialize_engine(self):
        """Initialize the TTS engine with optimal settings"""
        try:
            self.engine = pyttsx3.init()
            self.available_voices = self.engine.getProperty('voices')
            
            # Select the best available voice
            self._select_best_voice()
            
            # Configure for natural speech
            self._configure_engine()
            
            print(f"Enhanced TTS initialized successfully")
            print(f"Using voice: {self.current_voice}")
            
        except Exception as e:
            print(f"Failed to initialize TTS engine: {e}")
            self.engine = None
    
    def _select_best_voice(self):
        """Select the best available voice for natural speech"""
        if not self.available_voices:
            return
        
        system = platform.system()
        
        if system == "Darwin":  # macOS
            # Priority 1: Enhanced quality voices
            enhanced_voices = [v for v in self.available_voices 
                             if any(word in v.name.lower() for word in ['enhanced', 'premium', 'high'])]
            if enhanced_voices:
                self.current_voice = enhanced_voices[0]
                self.engine.setProperty('voice', self.current_voice.id)
                return
            
            # Priority 2: Female voices (often sound more natural)
            female_voices = [v for v in self.available_voices 
                           if any(word in v.name.lower() for word in ['female', 'samantha', 'victoria'])]
            if female_voices:
                self.current_voice = female_voices[0]
                self.engine.setProperty('voice', self.current_voice.id)
                return
            
            # Priority 3: Alex voice (high quality default on macOS)
            alex_voices = [v for v in self.available_voices if 'alex' in v.name.lower()]
            if alex_voices:
                self.current_voice = alex_voices[0]
                self.engine.setProperty('voice', self.current_voice.id)
                return
        
        # Fallback to first available voice
        self.current_voice = self.available_voices[0]
        self.engine.setProperty('voice', self.current_voice.id)
    
    def _configure_engine(self):
        """Configure engine settings for natural speech"""
        if not self.engine:
            return
        
        # Speech rate: 180-200 WPM for natural flow (not too slow, not too fast)
        self.engine.setProperty('rate', 190)
        
        # Volume: 0.9 for clear audio without being too loud
        self.engine.setProperty('volume', 0.9)
        
        # Pitch: 1.0 for natural pitch
        self.engine.setProperty('pitch', 1.0)
    
    def speak(self, text: str, priority: bool = False, wait: bool = True):
        """
        Speak text with enhanced naturalness
        
        Args:
            text: Text to speak
            priority: If True, interrupt current speech
            wait: If True, wait for speech to complete
        """
        if not self.engine or not text:
            print(f"TTS: {text}")
            return
        
        try:
            # Stop current speech if priority
            if priority:
                self.engine.stop()
                time.sleep(0.1)  # Brief pause for clean transition
            
            # Prepare text for better speech
            cleaned_text = self._prepare_text_for_speech(text)
            
            # Speak the text
            self.engine.say(cleaned_text)
            
            if wait:
                self.engine.runAndWait()
            else:
                # Start speech in background
                self.engine.startLoop(False)
                self.engine.iterate()
                self.engine.endLoop()
                
        except Exception as e:
            print(f"TTS error: {e}")
            print(f"TTS: {text}")
    
    def _prepare_text_for_speech(self, text: str) -> str:
        """
        Prepare text for more natural speech synthesis
        """
        if not text:
            return ""
        
        # Remove extra spaces and normalize
        text = ' '.join(text.split())
        
        # Add natural pauses for better rhythm
        text = text.replace('.', ' . ')
        text = text.replace(',', ' , ')
        text = text.replace('!', ' ! ')
        text = text.replace('?', ' ? ')
        text = text.replace(':', ' : ')
        text = text.replace(';', ' ; ')
        
        # Normalize spacing
        text = ' '.join(text.split())
        
        return text
    
    def stop_speech(self):
        """Stop current speech"""
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass
    
    def get_voice_info(self) -> dict:
        """Get information about current voice"""
        if not self.current_voice:
            return {}
        
        return {
            'name': self.current_voice.name,
            'id': self.current_voice.id,
            'languages': getattr(self.current_voice, 'languages', []),
            'gender': getattr(self.current_voice, 'gender', 'unknown'),
            'age': getattr(self.current_voice, 'age', 'unknown')
        }
    
    def list_available_voices(self) -> List[dict]:
        """List all available voices with details"""
        voices_info = []
        for voice in self.available_voices:
            voices_info.append({
                'name': voice.name,
                'id': voice.id,
                'languages': getattr(voice, 'languages', []),
                'gender': getattr(voice, 'gender', 'unknown'),
                'age': getattr(voice, 'age', 'unknown')
            })
        return voices_info
    
    def change_voice(self, voice_index: int) -> bool:
        """Change to a different voice by index"""
        if not self.engine or voice_index >= len(self.available_voices):
            return False
        
        try:
            self.current_voice = self.available_voices[voice_index]
            self.engine.setProperty('voice', self.current_voice.id)
            print(f"Changed to voice: {self.current_voice.name}")
            return True
        except Exception as e:
            print(f"Failed to change voice: {e}")
            return False

# Global TTS instance
tts_engine = EnhancedTTS()

def speak(text: str, priority: bool = False, wait: bool = True):
    """Global speak function"""
    tts_engine.speak(text, priority, wait)

def stop_speech():
    """Global stop speech function"""
    tts_engine.stop_speech()

def get_voice_info() -> dict:
    """Get current voice information"""
    return tts_engine.get_voice_info()

def list_voices() -> List[dict]:
    """List all available voices"""
    return tts_engine.list_available_voices()
