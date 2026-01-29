# PostureFix - README and Quick Start

## PostureFix - Real-time Posture Monitoring System

A real-time posture detection and correction system using computer vision, built with OpenCV and MediaPipe.

### Features

- **Real-time Pose Detection**: Uses MediaPipe for efficient body landmark detection
- **Posture Analysis**: Evaluates torso angle and shoulder balance
- **Smart Feedback**: State-based feedback system with configurable thresholds
- **Web Dashboard**: Flask-based dashboard for monitoring and configuration
- **Session Statistics**: Tracks good vs bad posture time

### Quick Start

#### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 2. Run with Dashboard

```bash
python main.py --mode dashboard
```

Then open your browser to: `http://127.0.0.1:5000`

#### 3. Run Detection Only (Camera Window)

```bash
python main.py --mode detection
```

### Configuration

Edit `config.py` or set environment variables:

```bash
# Camera settings
export CAMERA_ID=0
export TARGET_FPS=20

# Posture thresholds (degrees/pixels)
export TORSO_ANGLE_THRESHOLD=20.0
export SHOULDER_DIFF_THRESHOLD=5.0

# Feedback settings (seconds)
export BAD_POSTURE_DURATION=3.0

# Dashboard settings
export DASHBOARD_HOST=127.0.0.1
export DASHBOARD_PORT=5000
```

### Project Structure

```
PostureFix/
├── src/
│   ├── pose_detection/           # Pose detection module (MediaPipe)
│   ├── posture_analysis/         # Posture analysis logic
│   ├── feedback/                 # Feedback controller & hardware interface
│   ├── backend/                  # Flask API
│   ├── frontend/                 # Web dashboard
│   │   ├── templates/            # HTML
│   │   └── static/               # CSS, JS
│   └── posture_detection_system.py  # Main orchestrator
├── main.py                       # Application entry point
├── config.py                     # Configuration constants
└── requirements.txt              # Python dependencies
```

### System Architecture

```
Camera Feed
    ↓
[Pose Detection] (MediaPipe)
    ↓
[Posture Analysis] (Angle calculation)
    ↓
[Feedback Controller] (State-based logic)
    ↓
[Hardware Interface] (GPIO/Audio/Mock)
    ↓
[Dashboard API] (Flask endpoints)
    ↓
[Web Dashboard] (Real-time monitoring)
```

### API Endpoints

- `GET /health` - Health check
- `GET /api/posture/current` - Current posture status
- `POST /api/posture/update` - Update posture data
- `GET /api/session/stats` - Session statistics
- `GET /api/config/thresholds` - Get posture thresholds
- `POST /api/config/thresholds` - Update thresholds
- `GET /api/config/feedback` - Get feedback configuration

### Controls

**In Detection Window:**
- Press `q` to quit and view session summary

**In Dashboard:**
- Real-time posture status indicator
- Live metric values
- Session statistics with progress bar
- Configurable thresholds for calibration

### Feedback System

The feedback system uses a state-based approach:

1. **Good Posture** → No feedback
2. **Bad Posture for 3 seconds** → Feedback activates
3. **Intensity increases** → Over time in bad posture
4. **Immediate stop** → When posture corrects

Feedback modes:
- `mock` - Console output (default, for testing)
- `audio` - System beep (Windows)
- `gpio` - GPIO pins (hardware integration)

### Posture States

- **GOOD_POSTURE**: Torso angle within threshold, shoulders balanced
- **FORWARD_SLOUCH**: Torso leaning forward beyond threshold
- **SHOULDER_IMBALANCE**: Shoulder height difference exceeds threshold

### Performance

- Frame Rate: 15-20 FPS (configurable)
- Lightweight pose model for edge deployment
- Efficient angle calculations
- ~50-100 ms per frame (on standard hardware)

### Hardware Integration

Currently supports:
- **Mock Interface** (testing, console output)
- **Audio Interface** (Windows beep feedback)
- **GPIO Interface** (extensible for vibration motors, LEDs, etc)

### Future Improvements

- [ ] Multi-user detection
- [ ] User calibration mode
- [ ] Cloud sync for analytics
- [ ] ML-based posture classification
- [ ] Mobile dashboard app
- [ ] Posture history analytics

### Troubleshooting

**Camera not opening:**
- Check camera permissions
- Verify camera ID (try 0, 1, or 2)
- Ensure no other application is using the camera

**Dashboard not loading:**
- Check if port 5000 is available
- Verify Flask is running: `python -c "import flask; print(flask.__version__)"`
- Check browser console for errors

**No landmarks detected:**
- Ensure adequate lighting
- Position yourself in center of frame
- Make sure shoulders and hips are visible

### License

MIT License - See LICENSE file for details

### Contact & Support

For issues, suggestions, or contributions:
- GitHub Issues: [PostureFix Issues]
- Email: [contact info]
