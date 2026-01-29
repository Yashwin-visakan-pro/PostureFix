import cv2
import numpy as np
from datetime import datetime
from typing import Dict, Optional
from src.pose_detection import PoseDetector
from src.posture_analysis import PostureAnalyzer, PostureState
from src.feedback import FeedbackController, FeedbackConfig, MockHardwareInterface


class PostureDetectionSystem:
    """
    Main system that orchestrates pose detection, analysis, and feedback.
    """
    
    def __init__(self, camera_id: int = 0, target_fps: int = 20):
        """
        Initialize the posture detection system.
        
        Args:
            camera_id: Camera device ID
            target_fps: Target frames per second
        """
        self.camera_id = camera_id
        self.target_fps = target_fps
        self.frame_delay = int(1000 / target_fps)
        
        # Initialize components
        self.pose_detector = PoseDetector(static_image_mode=False, model_complexity=0)
        self.posture_analyzer = PostureAnalyzer()
        
        feedback_config = FeedbackConfig(bad_posture_duration=3.0)
        self.feedback_controller = FeedbackController(
            config=feedback_config,
            feedback_callback=self.on_feedback_triggered
        )
        
        self.hardware_interface = MockHardwareInterface()
        
        # System state
        self.is_running = False
        self.frame_count = 0
        self.session_data = {
            'start_time': None,
            'good_posture_time': 0.0,
            'bad_posture_time': 0.0,
            'total_frames': 0,
            'detections': []
        }
    
    def on_feedback_triggered(self, state: PostureState, intensity: float):
        """Callback for when feedback should be triggered."""
        print(f"[FEEDBACK] {state.value} detected at intensity {intensity:.2f}")
        self.hardware_interface.activate(intensity)
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        Process a single frame through the detection pipeline.
        
        Args:
            frame: Input video frame
            
        Returns:
            Dictionary with detection results.
        """
        result = {
            'frame': frame,
            'landmarks': None,
            'metrics': None,
            'feedback_status': None,
            'timestamp': datetime.now().isoformat()
        }
        
        # Detect pose
        landmarks = self.pose_detector.detect(frame)
        if not landmarks:
            return result
        
        result['landmarks'] = landmarks
        
        # Analyze posture
        metrics = self.posture_analyzer.analyze(landmarks)
        result['metrics'] = metrics
        
        # Update feedback
        feedback_triggered = self.feedback_controller.update(metrics.posture_state)
        result['feedback_status'] = self.feedback_controller.get_status()
        
        # Draw on frame
        result['frame'] = self.pose_detector.draw_landmarks(frame, landmarks)
        self._draw_metrics(result['frame'], metrics)
        
        # Track session data
        self._update_session_data(metrics)
        
        return result
    
    def _draw_metrics(self, frame: np.ndarray, metrics):
        """Draw metrics on the frame."""
        # Posture status
        color = (0, 255, 0) if metrics.posture_state == PostureState.GOOD_POSTURE else (0, 0, 255)
        status_text = f"Posture: {metrics.posture_state.value.upper()}"
        cv2.putText(frame, status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        
        # Metrics
        angle_text = f"Torso Angle: {metrics.torso_angle:.1f}°"
        cv2.putText(frame, angle_text, (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        shoulder_text = f"Shoulder Diff: {metrics.shoulder_difference:.1f}px"
        cv2.putText(frame, shoulder_text, (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    
    def _update_session_data(self, metrics):
        """Update session statistics."""
        if metrics.posture_state == PostureState.GOOD_POSTURE:
            self.session_data['good_posture_time'] += 1.0 / self.target_fps
        else:
            self.session_data['bad_posture_time'] += 1.0 / self.target_fps
        
        self.session_data['total_frames'] += 1
        self.session_data['detections'].append({
            'timestamp': datetime.now().isoformat(),
            'state': metrics.posture_state.value,
            'torso_angle': metrics.torso_angle,
            'shoulder_difference': metrics.shoulder_difference
        })
    
    def run(self):
        """Run the detection system with live camera feed."""
        cap = cv2.VideoCapture(self.camera_id)
        
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
        
        self.is_running = True
        self.session_data['start_time'] = datetime.now().isoformat()
        
        print("Starting posture detection system... Press 'q' to quit.")
        
        try:
            while self.is_running:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Resize for faster processing
                frame = cv2.resize(frame, (640, 480))
                
                # Process frame
                result = self.process_frame(frame)
                
                # Display
                cv2.imshow('PostureFix - Live Detection', result['frame'])
                
                # Handle key press
                key = cv2.waitKey(self.frame_delay) & 0xFF
                if key == ord('q'):
                    break
                
                self.frame_count += 1
                
                if self.frame_count % 30 == 0:
                    print(f"Frame {self.frame_count} processed | "
                          f"Good: {self.session_data['good_posture_time']:.1f}s | "
                          f"Bad: {self.session_data['bad_posture_time']:.1f}s")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            self.cleanup()
            print("System stopped.")
            print(f"Session Summary:\n"
                  f"  Total Frames: {self.session_data['total_frames']}\n"
                  f"  Good Posture Time: {self.session_data['good_posture_time']:.1f}s\n"
                  f"  Bad Posture Time: {self.session_data['bad_posture_time']:.1f}s")
    
    def cleanup(self):
        """Clean up system resources."""
        self.is_running = False
        self.pose_detector.release()
        self.hardware_interface.cleanup()


if __name__ == "__main__":
    system = PostureDetectionSystem(camera_id=0, target_fps=20)
    system.run()
