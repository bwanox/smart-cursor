# voice_control/config.py
"""
Configuration settings for the voice control system.
"""

import os
from typing import Dict, Any

class VoiceControlConfig:
    """Configuration class for voice control settings"""
    
    def __init__(self):
        # Wake word settings
        self.wake_word = "hey jarvis"
        self.wake_word_timeout = 30.0  # seconds
        
        # Audio settings
        self.sample_rate = 16000
        self.chunk_size = 8000
        self.channels = 1
        
        # Recognition settings
        self.command_timeout = 10.0  # seconds to listen for command after wake word
        self.silence_timeout = 3.0  # seconds of silence before stopping command listening
        self.fuzzy_match_threshold = 0.6
        
        # TTS settings
        self.tts_rate = 180  # words per minute - faster for more natural flow
        self.tts_volume = 0.9  # 0.0 to 1.0 - higher for clarity
        self.tts_voice_id = None  # None for default
        self.tts_pitch = 1.0  # Normal pitch for natural sound
        self.tts_enhanced_quality = True  # Prefer enhanced quality voices
        
        # Command settings
        self.enable_fuzzy_matching = True
        self.enable_command_history = True
        self.max_history_size = 100
        
        # Safety settings
        self.confirmation_for_destructive_actions = True
        self.max_cursor_movement = 500  # pixels
        self.enable_failsafe = True
        
        # Model settings
        self.model_path = "model"
        self.fallback_to_online = False
        
        # Logging settings
        self.enable_debug_logging = False
        self.log_commands = True
        self.log_audio_levels = False
    
    def load_from_file(self, filepath: str) -> bool:
        """Load configuration from a JSON file"""
        try:
            import json
            if os.path.exists(filepath):
                with open(filepath, 'r') as f:
                    config_data = json.load(f)
                
                # Update configuration with file data
                for key, value in config_data.items():
                    if hasattr(self, key):
                        setattr(self, key, value)
                
                print(f"Configuration loaded from {filepath}")
                return True
        except Exception as e:
            print(f"Failed to load configuration from {filepath}: {e}")
        
        return False
    
    def save_to_file(self, filepath: str) -> bool:
        """Save current configuration to a JSON file"""
        try:
            import json
            
            # Get all configuration attributes
            config_data = {}
            for attr in dir(self):
                if not attr.startswith('_') and not callable(getattr(self, attr)):
                    config_data[attr] = getattr(self, attr)
            
            # Save to file
            with open(filepath, 'w') as f:
                json.dump(config_data, f, indent=2)
            
            print(f"Configuration saved to {filepath}")
            return True
            
        except Exception as e:
            print(f"Failed to save configuration to {filepath}: {e}")
            return False
    
    def get_audio_settings(self) -> Dict[str, Any]:
        """Get audio-related configuration"""
        return {
            'sample_rate': self.sample_rate,
            'chunk_size': self.chunk_size,
            'channels': self.channels
        }
    
    def get_tts_settings(self) -> Dict[str, Any]:
        """Get text-to-speech configuration"""
        return {
            'rate': self.tts_rate,
            'volume': self.tts_volume,
            'voice_id': self.tts_voice_id
        }
    
    def validate(self) -> bool:
        """Validate configuration settings"""
        errors = []
        
        # Check audio settings
        if self.sample_rate <= 0:
            errors.append("Sample rate must be positive")
        if self.chunk_size <= 0:
            errors.append("Chunk size must be positive")
        if self.channels not in [1, 2]:
            errors.append("Channels must be 1 or 2")
        
        # Check timeout settings
        if self.wake_word_timeout <= 0:
            errors.append("Wake word timeout must be positive")
        if self.command_timeout <= 0:
            errors.append("Command timeout must be positive")
        if self.silence_timeout <= 0:
            errors.append("Silence timeout must be positive")
        
        # Check TTS settings
        if not 0.0 <= self.tts_volume <= 1.0:
            errors.append("TTS volume must be between 0.0 and 1.0")
        if self.tts_rate <= 0:
            errors.append("TTS rate must be positive")
        
        # Check fuzzy matching threshold
        if not 0.0 <= self.fuzzy_match_threshold <= 1.0:
            errors.append("Fuzzy match threshold must be between 0.0 and 1.0")
        
        if errors:
            print("Configuration validation errors:")
            for error in errors:
                print(f"  - {error}")
            return False
        
        return True

# Default configuration instance
default_config = VoiceControlConfig()

def get_config() -> VoiceControlConfig:
    """Get the current configuration instance"""
    return default_config

def load_config(filepath: str = "voice_control_config.json") -> VoiceControlConfig:
    """Load configuration from file and return the instance"""
    config = get_config()
    config.load_from_file(filepath)
    return config

def save_config(filepath: str = "voice_control_config.json") -> bool:
    """Save current configuration to file"""
    config = get_config()
    return config.save_to_file(filepath)

