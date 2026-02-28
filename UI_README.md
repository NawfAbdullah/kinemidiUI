# XMusic UI - Dance to Music Generator

A modern web-based UI for generating music from dance videos using deep learning.

## Features

✨ **Modern Web Interface**
- Clean, intuitive UI for video upload and music generation
- Real-time progress tracking
- Responsive design (works on desktop and mobile)

🎵 **Music Generation**
- Extract dance movements from video
- Generate synchronized music using trained model
- Adjustable parameters for different styles
  - Temperature: Control randomness (0.1-2.0)
  - Top-K: Control diversity (10-150)

🎬 **Media Playback**
- Play original video and generated audio
- Synchronized playback (play video and music together)
- Download generated WAV files

📊 **Generation History**
- View recent generations
- Track generation status and timing

## Setup

### 1. Install Dependencies

```bash
# Activate virtual environment
.\virt\Scripts\Activate.ps1

# Install Flask dependencies
pip install torch numpy pyyaml pretty_midi scipy opencv-python mediapipe     
pip install -r requirements_ui.txt
```

### 2. Run the Web Server

```bash
# Make sure virtual environment is activated
python app.py
```

The server will start at `http://localhost:5000`

### 3. Use the UI

1. **Upload**: Click or drag a video file (.mp4, .avi, .mov, .mkv)
2. **Configure**: Adjust temperature and top-k parameters
3. **Generate**: Click "Generate Music" to start processing
4. **Wait**: Monitor progress in real-time
5. **Playback**: Watch video and listen to generated music together
6. **Download**: Save generated audio as WAV

## Parameters Explained

### Temperature (0.1 - 2.0)
- **0.1-0.5**: Very consistent, predictable music
- **1.0-1.5**: Balanced (default: 1.2)
- **1.5-2.0**: Very random, creative variations

### Top-K (10 - 150)
- **10-30**: Consistent, less diverse
- **40-100**: Balanced, natural (default: 100)
- **100-150**: Very diverse, varied style

### Post-Processing
- Enhanced music quality and coherence
- Recommended for best results (enabled by default)

## File Structure

```
XMusic/
├── app.py                 # Flask application
├── generate.py            # Command-line generation script
├── midi_player.py         # MIDI to audio conversion
├── checkpoints/
│   └── best_model.pt      # Trained model
├── configs/
│   └── default.yaml       # Configuration
├── src/
│   ├── inference.py       # Generation pipeline
│   ├── music_generator.py # Model architecture
│   ├── dance_extractor.py # Dance feature extraction
│   └── music_encoder.py   # Music encoding
├── templates/
│   └── index.html         # Web UI template
├── static/
│   ├── style.css          # Styling
│   └── script.js          # Frontend logic
└── virt/                  # Virtual environment
```

## Browser Compatibility

- Chrome/Chromium 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5000 to 5001
```

### CUDA/GPU Issues
The model automatically detects GPU availability. If you encounter issues:
1. Check PyTorch/CUDA installation
2. Run on CPU by modifying `app.py`:
```python
generator = DanceToMusicInference(
    model_path,
    config_path,
    device='cpu'  # Force CPU
)
```

### Large Video Files
- Maximum file size: 500MB
- Recommended: Under 100MB for faster processing
- Supported formats: MP4, AVI, MOV, MKV, FLV, WMV

## Performance Tips

1. **Reduce video length** for faster generation (< 1 minute)
2. **Use consistent quality** videos for better results
3. **Adjust parameters** based on desired style
4. **Keep browser tab open** during generation for progress updates

## Command-Line Alternative

You can still use the original command-line tool:

```bash
python generate.py "path/to/video.mp4" \
    --output "output.mid" \
    --export-audio "output.wav" \
    --temperature 1.2 \
    --top-k 100
```

## API Endpoints

- `POST /api/upload` - Upload video file
- `POST /api/generate` - Start music generation
- `GET /api/status/<job_id>` - Get generation status
- `GET /api/download/<job_id>` - Download WAV file
- `GET /api/history` - Get generation history

## License

See main project for details.

## Support

For issues or questions, refer to the main XMusic documentation.
