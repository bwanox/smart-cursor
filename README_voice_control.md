# Voice Control System

## Overview
The voice control system provides hands-free computer control using natural language commands. It uses offline speech recognition for privacy and reliability.

## Key Features

### 🎯 Smart Wake Word Detection
- **Wake Word**: "hey jarvis" (configurable)
- **Smart Listening**: Only processes commands after wake word detection
- **Automatic Return**: Returns to wake word listening mode after each command
- **False triggers are possible**: a wake word is not authentication; review the safety notes in README.md.

### 🔇 How It Works
1. **Wake Word Mode**: System continuously listens for "hey jarvis"
2. **Command Mode**: After wake word detected, listens for your command
3. **Processing**: Executes the recognized command
4. **Return**: Automatically returns to wake word listening mode

### ⏰ Timeout Settings
- **Command Timeout**: 10 seconds to speak command after wake word
- **Silence Timeout**: 3 seconds of silence returns to wake word mode
- **Wake Word Timeout**: 30 seconds for wake word detection (configurable)

## Usage

### Starting Voice Control
```bash
python voice_control.py
```

### Interactive Testing
```bash
python voice_control.py interactive
```

### Test Smart Listening
```bash
python test_smart_voice_control.py
```

## Available Commands

### Cursor Control
- "move left/right/up/down/center"
- "click", "right click", "double click"
- "scroll up/down/left/right"

### Volume Control
- "volume up/down/mute/unmute"
- "set volume 50"

### Applications
- "open Safari", "launch Calculator"
- "open google.com", "go to github.com"

### Text Input
- "type hello world"
- "press enter", "hit space"

### System Commands
- "take screenshot"
- "go back", "refresh", "new tab"

## Configuration

The system can be configured via `voice_control_config.json`:

```json
{
  "wake_word": "hey jarvis",
  "command_timeout": 10.0,
  "silence_timeout": 3.0,
  "sample_rate": 16000,
  "tts_rate": 180,
  "tts_volume": 0.9
}
```

## Troubleshooting

### Common Issues
1. **No wake word detection**: Check microphone permissions and Vosk model installation
2. **Commands not recognized**: Speak clearly and ensure wake word is said first
3. **False wake word triggers**: Adjust `wake_similarity_threshold` in code

### Requirements
- Python 3.7+
- Vosk offline speech recognition model
- Microphone access
- Required packages: `vosk`, `sounddevice`, `pyttsx3`

## Architecture

- **OfflineSTT**: Core speech recognition with wake word detection
- **CommandParser**: Natural language command understanding
- **CommandExecutor**: Command execution and management
- **EnhancedTTS**: High-quality text-to-speech output

The system is designed to be privacy-focused (offline) and user-friendly with clear visual feedback about its current state.
