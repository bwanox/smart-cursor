#!/usr/bin/env python3
"""
Setup script for Offline Whisper Voice Recognition
Installs all required dependencies for high-accuracy offline speech recognition
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python {version.major}.{version.minor} is not supported")
        print("💡 Please use Python 3.8 or higher")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_dependencies():
    """Install required Python packages"""
    print("\n📦 Installing Python dependencies...")
    
    # Core packages
    packages = [
        ("faster-whisper", "Fast Whisper for speed"),
        ("openai-whisper", "OpenAI Whisper for compatibility"),
        ("huggingface-hub", "Model downloading"),
        ("torch", "PyTorch for model loading"),
        ("sounddevice", "Audio input/output"),
        ("numpy", "Numerical computing"),
        ("vosk", "Fallback speech recognition")
    ]
    
    success_count = 0
    for package, description in packages:
        if run_command(f"pip install {package}", f"Installing {description}"):
            success_count += 1
        else:
            print(f"⚠️  {description} installation failed, continuing...")
    
    print(f"\n📊 Installation Summary: {success_count}/{len(packages)} packages installed")
    return success_count >= 4  # Need at least core packages

def create_model_directory():
    """Create directory for storing Whisper models"""
    print("\n📁 Setting up model directory...")
    
    model_dir = "whisper_models"
    try:
        os.makedirs(model_dir, exist_ok=True)
        print(f"✅ Model directory created: {model_dir}")
        return True
    except Exception as e:
        print(f"❌ Failed to create model directory: {e}")
        return False

def test_imports():
    """Test if all packages can be imported"""
    print("\n🧪 Testing package imports...")
    
    test_packages = [
        ("faster_whisper", "Fast Whisper"),
        ("whisper", "OpenAI Whisper"),
        ("huggingface_hub", "Hugging Face Hub"),
        ("torch", "PyTorch"),
        ("sounddevice", "Sound Device"),
        ("numpy", "NumPy"),
        ("vosk", "Vosk")
    ]
    
    success_count = 0
    for package, name in test_packages:
        try:
            __import__(package)
            print(f"✅ {name} imported successfully")
            success_count += 1
        except ImportError as e:
            print(f"❌ {name} import failed: {e}")
    
    print(f"\n📊 Import Test Summary: {success_count}/{len(test_packages)} packages working")
    return success_count >= 5  # Need most packages working

def download_sample_model():
    """Download a small Whisper model for testing"""
    print("\n📥 Downloading sample Whisper model...")
    
    try:
        from huggingface_hub import snapshot_download
        
        print("🌐 Downloading whisper-tiny model (smallest, fastest)...")
        print("💡 This may take a few minutes depending on your internet speed")
        
        local_path = snapshot_download(
            repo_id="openai/whisper-tiny",
            local_dir="whisper_models/whisper-tiny",
            local_dir_use_symlinks=False
        )
        
        print(f"✅ Sample model downloaded to: {local_path}")
        return True
        
    except ImportError:
        print("⚠️  Hugging Face Hub not available, skipping model download")
        print("💡 You can download models manually later")
        return False
    except Exception as e:
        print(f"❌ Model download failed: {e}")
        print("💡 You can download models manually later")
        return False

def create_test_script():
    """Create a test script for the offline system"""
    print("\n📝 Creating test script...")
    
    test_script = '''#!/usr/bin/env python3
"""
Test script for Offline Whisper Voice Recognition
"""

from voice_control.offline_whisper_stt import OfflineWhisperSTT

def test_offline_whisper():
    """Test the offline Whisper system"""
    print("🧪 Testing Offline Whisper System")
    print("=" * 40)
    
    try:
        # Initialize with tiny model for testing
        stt = OfflineWhisperSTT(model_size="tiny")
        
        print("✅ Offline Whisper initialized successfully!")
        print(f"📊 Model Info: {stt.get_model_info()}")
        
        # Test accuracy
        stt.benchmark_accuracy()
        
        print("\n🎉 Offline Whisper is ready!")
        print("💡 Use stt.smart_listen(on_command=handle_command) to start voice control")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        print("💡 Check the setup and try again")

if __name__ == "__main__":
    test_offline_whisper()
'''
    
    try:
        with open("test_offline_whisper.py", "w") as f:
            f.write(test_script)
        print("✅ Test script created: test_offline_whisper.py")
        return True
    except Exception as e:
        print(f"❌ Failed to create test script: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Offline Whisper Voice Recognition Setup")
    print("=" * 50)
    print("This will install all dependencies for high-accuracy offline speech recognition")
    print()
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Core dependencies installation failed")
        return False
    
    # Create model directory
    if not create_model_directory():
        print("❌ Failed to create model directory")
        return False
    
    # Test imports
    if not test_imports():
        print("❌ Package import test failed")
        return False
    
    # Download sample model
    download_sample_model()
    
    # Create test script
    create_test_script()
    
    print("\n🎉 Setup completed successfully!")
    print("\n💡 Next steps:")
    print("1. Test the system: python test_offline_whisper.py")
    print("2. Use in your app: from voice_control.offline_whisper_stt import OfflineWhisperSTT")
    print("3. Start voice control: stt.smart_listen(on_command=handle_command)")
    print("\n🔒 Your voice recognition will be completely offline!")
    print("🎯 High accuracy for English and accents")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
