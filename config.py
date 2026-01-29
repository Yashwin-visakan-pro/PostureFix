"""
PostureFix - Configuration and Constants
"""

import os

# Environment
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

# Camera
CAMERA_ID = int(os.getenv('CAMERA_ID', '0'))
TARGET_FPS = int(os.getenv('TARGET_FPS', '20'))
FRAME_WIDTH = int(os.getenv('FRAME_WIDTH', '640'))
FRAME_HEIGHT = int(os.getenv('FRAME_HEIGHT', '480'))

# Pose Detection
POSE_MODEL_COMPLEXITY = int(os.getenv('POSE_MODEL_COMPLEXITY', '0'))
MIN_DETECTION_CONFIDENCE = float(os.getenv('MIN_DETECTION_CONFIDENCE', '0.5'))

# Posture Analysis
TORSO_ANGLE_THRESHOLD = float(os.getenv('TORSO_ANGLE_THRESHOLD', '20.0'))
SHOULDER_DIFF_THRESHOLD = float(os.getenv('SHOULDER_DIFF_THRESHOLD', '5.0'))

# Feedback
BAD_POSTURE_DURATION = float(os.getenv('BAD_POSTURE_DURATION', '3.0'))
FEEDBACK_INTENSITY_RATE = float(os.getenv('FEEDBACK_INTENSITY_RATE', '0.1'))
MAX_FEEDBACK_INTENSITY = float(os.getenv('MAX_FEEDBACK_INTENSITY', '1.0'))

# Dashboard
DASHBOARD_HOST = os.getenv('DASHBOARD_HOST', '127.0.0.1')
DASHBOARD_PORT = int(os.getenv('DASHBOARD_PORT', '5000'))

# Hardware
HARDWARE_MODE = os.getenv('HARDWARE_MODE', 'mock')  # mock, audio, gpio
