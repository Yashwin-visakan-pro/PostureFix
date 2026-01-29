# PostureFix - Quick Start Guide

## Installation

### 1. Prerequisites
- Python 3.10+ (tested with Python 3.13)
- Webcam/Camera device
- Windows/Linux/macOS

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note:** If you encounter protobuf import errors, they've been resolved with the updated requirements.txt.

---

## Running PostureFix

### Option 1: Dashboard Mode (Recommended)
Includes web-based monitoring and configuration.

```bash
python main.py --mode dashboard
```

Then open your browser:
```
http://127.0.0.1:5000
```

**Features:**
- Live posture status indicator
- Real-time metrics (torso angle, shoulder balance)
- Session statistics with progress tracking
- Configurable posture thresholds
- Responsive web interface

### Option 2: Detection-Only Mode
Direct camera feed with local visualization, no web interface.

```bash
python main.py --mode detection
```

**Controls:**
- Press `q` to quit
- Session summary displayed on exit

---

## Testing

Verify all components are working:

```bash
python test_components.py
```

Expected output:
```
All tests PASSED! ✓
```

---

## Configuration

### Environment Variables

Edit `.env` file or set system environment variables:

```bash
# Camera
export CAMERA_ID=0
export TARGET_FPS=20

# Posture thresholds
export TORSO_ANGLE_THRESHOLD=20.0
export SHOULDER_DIFF_THRESHOLD=5.0

# Feedback timing
export BAD_POSTURE_DURATION=3.0

# Dashboard
export DASHBOARD_HOST=127.0.0.1
export DASHBOARD_PORT=5000
```

Or edit `config.py` directly.

---

## Dashboard Features

### Status Panel
- Large indicator showing GOOD/BAD posture
- Real-time status with timestamp

### Metrics Panel
- **Torso Angle** (degrees): Forward lean detection
  - 0° = Perfect vertical
  - >20° = Slouching
- **Shoulder Balance** (pixels): Height difference
  - <5px = Balanced
  - >5px = Imbalanced
- **Feedback Intensity** (%): Current feedback strength

### Session Statistics
- Time in good/bad posture
- Good posture percentage
- Total frames processed
- Progress bar visualization

### Configuration
- Adjust torso angle threshold
- Adjust shoulder balance threshold
- Changes apply immediately

---

## System Architecture

```
┌─────────────┐
│   Camera    │
└──────┬──────┘
       │
┌──────▼──────────────┐
│ Pose Detection      │ (MediaPipe)
│ - Extract landmarks │
└──────┬──────────────┘
       │
┌──────▼─────────────┐
│ Posture Analysis   │
│ - Calculate angles │
│ - Classify state   │
└──────┬─────────────┘
       │
┌──────▼────────────────┐
│ Feedback Controller   │
│ - State management    │
│ - Intensity control   │
└──────┬────────────────┘
       │
       ├─────────────────────┐
       │                     │
┌──────▼─────────┐  ┌────────▼──────┐
│ Hardware I/O   │  │ Flask API      │
│ (Audio/GPIO)   │  │ (JSON updates) │
└────────────────┘  └────────┬───────┘
                             │
                    ┌────────▼──────────┐
                    │ Web Dashboard    │
                    │ (HTML/CSS/JS)    │
                    └─────────────────────┘
```

---

## Posture States

### 1. GOOD_POSTURE ✓
- Torso angle within threshold
- Shoulders balanced
- **Feedback:** None

### 2. FORWARD_SLOUCH ⚠
- Torso leaning forward
- **Feedback:** Activates after 3 seconds

### 3. SHOULDER_IMBALANCE ⚠
- Uneven shoulder height
- **Feedback:** Activates after 3 seconds

---

## Feedback Behavior

1. **Detection**: Bad posture detected
2. **Wait Period**: 3 seconds (configurable)
3. **Activation**: Feedback triggers if posture persists
4. **Escalation**: Intensity increases gradually
5. **Recovery**: Stops immediately on correction

This prevents false positives and avoids annoying the user with momentary adjustments.

---

## Keyboard Shortcuts

### In Camera Window (Detection Mode)
- `q` - Quit and display summary

### In Dashboard (Web UI)
- Refresh button - Manual update
- "Update" buttons - Apply configuration changes

---

## Troubleshooting

### Camera Not Opening
```bash
# Check camera device
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
# Try different IDs: 0, 1, 2, etc.
```

### Dashboard Not Loading
```bash
# Check if port 5000 is available
netstat -an | findstr :5000  # Windows
lsof -i :5000              # Linux/macOS
```

### No Landmarks Detected
- Ensure adequate lighting
- Position yourself in center of frame
- Make sure shoulders and hips are visible
- Check minimum detection confidence setting

### Import Errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

## Performance Tips

### Improve Detection
- **Better Lighting**: Well-lit environment
- **Camera Distance**: 1-2 meters from camera
- **Clothing**: Avoid loose/baggy clothing
- **Angle**: Face camera straight on

### Optimize System
- Lower `TARGET_FPS` for slower hardware (15 FPS)
- Use `POSE_MODEL_COMPLEXITY=0` (already default)
- Close other applications
- Check CPU/Memory usage

### Frame Rate Reference
- Modern Laptop: 20 FPS @ 640x480
- Older Hardware: 10-15 FPS @ 640x480
- Raspberry Pi: 5-10 FPS @ 320x240

---

## Next Steps

1. **Run Tests**: `python test_components.py`
2. **Start Dashboard**: `python main.py --mode dashboard`
3. **Configure Thresholds**: Adjust in web interface
4. **Monitor Session**: Check statistics in real-time
5. **Integrate Hardware**: Extend `HardwareInterface` for your device

---

## File Structure

```
PostureFix/
├── main.py                     # Application entry
├── config.py                   # Configuration
├── test_components.py          # Unit tests
├── requirements.txt            # Dependencies
├── README.md                   # Full documentation
│
├── src/
│   ├── pose_detection/         # MediaPipe integration
│   ├── posture_analysis/       # Angle & state logic
│   ├── feedback/               # Feedback control
│   ├── backend/                # Flask API
│   ├── frontend/               # Web dashboard
│   │   ├── templates/
│   │   │   └── index.html
│   │   └── static/
│   │       ├── style.css
│   │       └── dashboard.js
│   └── posture_detection_system.py  # Main orchestrator
```

---

## Support

For issues or questions:
1. Check [README.md](README.md) for detailed documentation
2. Run [test_components.py](test_components.py) to verify setup
3. Check logs in console for error messages
4. Ensure all dependencies are correctly installed

---

**PostureFix v0.1.0** - Real-time Posture Monitoring System
