import numpy as np
from enum import Enum
from typing import Dict, Tuple
from dataclasses import dataclass


class PostureState(Enum):
    """Posture classification states."""
    GOOD_POSTURE = "good"
    FORWARD_SLOUCH = "slouch"
    SHOULDER_IMBALANCE = "imbalance"


@dataclass
class PostureMetrics:
    """Data class for posture metrics."""
    torso_angle: float
    shoulder_difference: float
    posture_state: PostureState
    confidence: float


class PostureAnalyzer:
    """
    Analyzes posture using landmark positions.
    Calculates angles and classifies posture state.
    """
    
    def __init__(self, 
                 torso_angle_threshold: float = 20.0,
                 shoulder_diff_threshold: float = 5.0):
        """
        Initialize posture analyzer.
        
        Args:
            torso_angle_threshold: Max forward lean angle in degrees.
            shoulder_diff_threshold: Max shoulder height difference in pixels.
        """
        self.torso_angle_threshold = torso_angle_threshold
        self.shoulder_diff_threshold = shoulder_diff_threshold
    
    def calculate_torso_angle(self, landmarks: Dict) -> float:
        """
        Calculate the torso angle (forward lean).
        Uses shoulder and hip alignment.
        
        Angle = 0° is perfectly vertical (good posture).
        Positive angle = forward slouch.
        
        Args:
            landmarks: Detected landmarks
            
        Returns:
            Torso angle in degrees.
        """
        if not all(k in landmarks for k in ['left_shoulder', 'right_shoulder', 'left_hip', 'right_hip']):
            return 0.0
        
        # Calculate center points
        shoulder_x = (landmarks['left_shoulder']['x'] + landmarks['right_shoulder']['x']) / 2
        shoulder_y = (landmarks['left_shoulder']['y'] + landmarks['right_shoulder']['y']) / 2
        
        hip_x = (landmarks['left_hip']['x'] + landmarks['right_hip']['x']) / 2
        hip_y = (landmarks['left_hip']['y'] + landmarks['right_hip']['y']) / 2
        
        # Vector from hip to shoulder
        dx = shoulder_x - hip_x
        dy = shoulder_y - hip_y
        
        # Angle from vertical (90° = perfectly vertical)
        angle_rad = np.arctan2(dx, -dy)
        angle_deg = np.degrees(angle_rad)
        
        return angle_deg
    
    def calculate_shoulder_difference(self, landmarks: Dict) -> float:
        """
        Calculate shoulder height imbalance.
        
        Args:
            landmarks: Detected landmarks
            
        Returns:
            Absolute difference in shoulder height (pixels).
        """
        if not all(k in landmarks for k in ['left_shoulder', 'right_shoulder']):
            return 0.0
        
        left_y = landmarks['left_shoulder']['y']
        right_y = landmarks['right_shoulder']['y']
        
        return abs(left_y - right_y)
    
    def analyze(self, landmarks: Dict) -> PostureMetrics:
        """
        Analyze posture from landmarks.
        
        Args:
            landmarks: Detected landmarks
            
        Returns:
            PostureMetrics with state and angles.
        """
        torso_angle = self.calculate_torso_angle(landmarks)
        shoulder_diff = self.calculate_shoulder_difference(landmarks)
        
        # Determine posture state
        posture_state = PostureState.GOOD_POSTURE
        confidence = 1.0
        
        # Check for forward slouch
        if abs(torso_angle) > self.torso_angle_threshold:
            posture_state = PostureState.FORWARD_SLOUCH
            confidence = min(1.0, abs(torso_angle) / (self.torso_angle_threshold * 2))
        
        # Check for shoulder imbalance
        elif shoulder_diff > self.shoulder_diff_threshold:
            posture_state = PostureState.SHOULDER_IMBALANCE
            confidence = min(1.0, shoulder_diff / (self.shoulder_diff_threshold * 2))
        
        return PostureMetrics(
            torso_angle=torso_angle,
            shoulder_difference=shoulder_diff,
            posture_state=posture_state,
            confidence=confidence
        )
    
    def update_thresholds(self, torso_angle: float = None, shoulder_diff: float = None):
        """
        Update posture thresholds for user calibration.
        
        Args:
            torso_angle: New torso angle threshold.
            shoulder_diff: New shoulder difference threshold.
        """
        if torso_angle is not None:
            self.torso_angle_threshold = torso_angle
        if shoulder_diff is not None:
            self.shoulder_diff_threshold = shoulder_diff
