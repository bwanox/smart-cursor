# 🚀 Fast Whisper Setup for M2 MacBook

## Overview
This guide will help you set up Fast Whisper on your M2 MacBook for lightning-fast voice recognition with GPU acceleration using Metal Performance Shaders (MPS).

## 🖥️ **M2 MacBook Benefits**
- **Metal Performance Shaders (MPS)**: GPU acceleration for AI models
- **Unified Memory**: Fast data transfer between CPU and GPU
- **Neural Engine**: Dedicated AI processing unit
- **ARM64 Architecture**: Optimized for machine learning workloads

## 📦 **Installation Steps**

### 1. **Activate Virtual Environment**
```bash
# Run from the repository root
source env/bin/activate
```

### 2. **Install Fast Whisper Dependencies**
```bash
# Install Fast Whisper (much faster than OpenAI's whisper)
pip install faster-whisper

# Install PyTorch with MPS support for M2
pip install torch torchvision torchaudio

# Install optimization libraries
pip install transformers accelerate

# Or install all at once
pip install -r requirements_fast_whisper.txt
```

### 3. **Verify MPS Support**
```bash
python -c "import torch; print('MPS available:', torch.backends.mps.is_available())"
```

## ⚡ **Performance Optimizations**

### **Model Size Selection**
- **`tiny`**: Fastest, lowest accuracy (~39MB)
- **`base`**: Balanced speed/accuracy (~74MB) ⭐ **Recommended**
- **`small`**: Better accuracy, slower (~244MB)
- **`medium`**: High accuracy, slower (~769MB)
- **`large`**: Best accuracy, slowest (~1550MB)

### **M2-Specific Settings**
```python
# Auto-detect M2 Mac
device = "mps"  # Metal Performance Shaders
compute_type = "float16"  # Faster than float32
cpu_threads = 8  # M2 has 8 CPU cores
```

## 🧪 **Testing Performance**

### **Run Benchmark Test**
```bash
python test_fast_whisper.py
```

### **Expected Performance on M2**
- **Wake word detection**: < 100ms (Vosk)
- **Command recognition**: 0.5x - 1.5x real-time (Fast Whisper)
- **Memory usage**: 200-500MB depending on model size

## 🔄 **Hybrid System Setup**

### **Best of Both Worlds**
- **Vosk**: Fast wake word detection
- **Fast Whisper**: High accuracy command recognition

### **Usage**
```python
from voice_control.hybrid_stt import HybridSTT

# Initialize hybrid system
stt = HybridSTT(wake_word="hey jarvis")

# Start voice control
stt.smart_listen(on_command=handle_command)
```

## 🚨 **Troubleshooting**

### **Common Issues**

#### **"MPS not available"**
```bash
# Check PyTorch version
python -c "import torch; print(torch.__version__)"

# Reinstall PyTorch with MPS support
pip uninstall torch torchvision torchaudio
pip install torch torchvision torchaudio
```

#### **"CUDA not available"**
This is normal on M2 Mac - it uses MPS instead of CUDA.

#### **Memory Issues**
- Use smaller model sizes (`tiny`, `base`)
- Close other applications
- Restart Python process

### **Performance Tips**
1. **Use `base` model** for best speed/accuracy balance
2. **Keep audio chunks small** (4096 samples)
3. **Process in batches** for efficiency
4. **Use float16** computation type
5. **Optimize audio settings** (16kHz, mono)

## 📊 **Performance Comparison**

| System | Wake Word | Commands | Accuracy | Speed |
|--------|-----------|----------|----------|-------|
| **Vosk Only** | ⚡ Fast | ⚡ Fast | 🟡 Good | 🟡 Good |
| **Fast Whisper Only** | 🟡 Good | 🚀 Fast | 🟢 Excellent | 🟢 Excellent |
| **Hybrid** | ⚡ Fast | 🚀 Fast | 🟢 Excellent | 🟢 Excellent |

## 🎯 **Recommended Setup**

### **For Development/Testing**
```python
stt = FastWhisperSTT(model_size="tiny", device="mps")
```

### **For Production Use**
```python
stt = HybridSTT(wake_word="hey jarvis", use_fast_whisper=True)
```

### **For Offline Use**
```python
stt = OfflineSTT(wake_word="hey jarvis")  # Vosk only
```

## 🔮 **Future Optimizations**

- **Neural Engine**: Apple's dedicated AI processor
- **Core ML**: Native iOS/macOS machine learning
- **Model Quantization**: INT8 models for speed
- **Streaming**: Real-time transcription

## 📚 **Additional Resources**

- [Fast Whisper Documentation](https://github.com/guillaumekln/faster-whisper)
- [PyTorch MPS Guide](https://pytorch.org/docs/stable/notes/mps.html)
- [Apple Metal Performance Shaders](https://developer.apple.com/metal/pytorch/)

---

**🎉 You're now ready to experience lightning-fast voice recognition on your M2 MacBook!**
