import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List, Tuple, Optional


class PoseDetector:
    """
    Detects body landmarks using MediaPipe Pose model.
    Extracts key landmarks: shoulders, hips, and neck.
    """
    
    def __init__(self, static_image_mode=False, model_complexity=0):
        """
        Initialize MediaPipe Pose detector.
        
        Args:
            static_image_mode: If False, model is optimized for video.
            model_complexity: 0 (lightweight), 1 (full).
        """
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=static_image_mode,
            model_complexity=model_complexity,
            smooth_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Key landmark indices
        self.LANDMARK_INDICES = {
            'left_shoulder': 11,
            'right_shoulder': 12,
            'left_hip': 23,
            'right_hip': 24,
        }
    
    def detect(self, frame: np.ndarray) -> Optional[Dict]:
        """
        Detect pose landmarks in a frame.
        
        Args:
            frame: Input video frame (BGR format)
            
        Returns:
            Dictionary with detected landmarks or None if detection fails.
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)
        
        if not results.pose_landmarks:
            return None
        
        landmarks = results.pose_landmarks.landmark
        h, w, _ = frame.shape
        
        # Extract key landmarks
        detected = {}
        for name, idx in self.LANDMARK_INDICES.items():
            landmark = landmarks[idx]
            detected[name] = {
                'x': landmark.x * w,
                'y': landmark.y * h,
                'z': landmark.z,
                'visibility': landmark.visibility
            }
        
        # Calculate neck (midpoint of shoulders)
        left_shoulder = detected['left_shoulder']
        right_shoulder = detected['right_shoulder']
        detected['neck'] = {
            'x': (left_shoulder['x'] + right_shoulder['x']) / 2,
            'y': (left_shoulder['y'] + right_shoulder['y']) / 2,
            'z': (left_shoulder['z'] + right_shoulder['z']) / 2,
            'visibility': min(left_shoulder['visibility'], right_shoulder['visibility'])
        }
        
        return detected
    
    def draw_landmarks(self, frame: np.ndarray, landmarks: Dict) -> np.ndarray:
        """
        Draw detected landmarks on the frame.
        
        Args:
            frame: Input frame
            landmarks: Detected landmarks
            
        Returns:
            Frame with drawn landmarks.
        """
        if not landmarks:
            return frame
        
        frame_copy = frame.copy()
        
        # Draw circles on landmarks
        for name, point in landmarks.items():
            x = int(point['x'])
            y = int(point['y'])
            cv2.circle(frame_copy, (x, y), 5, (0, 255, 0), -1)
        
        # Draw lines between shoulders and hips
        if all(k in landmarks for k in ['left_shoulder', 'right_shoulder', 'left_hip', 'right_hip']):
            shoulders = [landmarks['left_shoulder'], landmarks['right_shoulder']]
            hips = [landmarks['left_hip'], landmarks['right_hip']]
            
            cv2.line(frame_copy, 
                    (int(shoulders[0]['x']), int(shoulders[0]['y'])),
                    (int(hips[0]['x']), int(hips[0]['y'])),
                    (255, 0, 0), 2)
            
            cv2.line(frame_copy,
                    (int(shoulders[1]['x']), int(shoulders[1]['y'])),
                    (int(hips[1]['x']), int(hips[1]['y'])),
                    (255, 0, 0), 2)
        
        return frame_copy
    
    def release(self):
        """Release pose detector resources."""
        self.pose.close()
