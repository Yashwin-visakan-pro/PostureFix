"""
Test script to verify PostureFix components work correctly.
"""

import sys


def test_imports():
    """Test all module imports."""
    print("Testing imports...")
    try:
        from src.pose_detection import PoseDetector
        print("[OK] PoseDetector imported")
        
        from src.posture_analysis import PostureAnalyzer, PostureState
        print("[OK] PostureAnalyzer imported")
        
        from src.feedback import FeedbackController, FeedbackConfig, MockHardwareInterface
        print("[OK] Feedback modules imported")
        
        from src.posture_detection_system import PostureDetectionSystem
        print("[OK] PostureDetectionSystem imported")
        
        from src.backend.api import DashboardAPI
        print("[OK] DashboardAPI imported")
        
        return True
    except Exception as e:
        print(f"[ERROR] Import failed: {e}")
        return False


def test_posture_analyzer():
    """Test posture analyzer logic."""
    print("\nTesting PostureAnalyzer...")
    try:
        from src.posture_analysis import PostureAnalyzer, PostureState
        
        analyzer = PostureAnalyzer(torso_angle_threshold=20.0, shoulder_diff_threshold=5.0)
        print("[OK] PostureAnalyzer initialized")
        
        # Test with mock landmarks
        landmarks = {
            'left_shoulder': {'x': 100, 'y': 150, 'z': 0, 'visibility': 1.0},
            'right_shoulder': {'x': 200, 'y': 150, 'z': 0, 'visibility': 1.0},
            'left_hip': {'x': 110, 'y': 300, 'z': 0, 'visibility': 1.0},
            'right_hip': {'x': 190, 'y': 300, 'z': 0, 'visibility': 1.0},
            'neck': {'x': 150, 'y': 150, 'z': 0, 'visibility': 1.0}
        }
        
        metrics = analyzer.analyze(landmarks)
        print(f"[OK] Analyzed posture: {metrics.posture_state.value}")
        print(f"     Torso angle: {metrics.torso_angle:.2f} degrees")
        print(f"     Shoulder diff: {metrics.shoulder_difference:.2f} pixels")
        print(f"     Confidence: {metrics.confidence:.2f}")
        
        return True
    except Exception as e:
        print(f"[ERROR] PostureAnalyzer test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_feedback_controller():
    """Test feedback controller logic."""
    print("\nTesting FeedbackController...")
    try:
        from src.posture_analysis import PostureState
        from src.feedback import FeedbackController, FeedbackConfig
        
        config = FeedbackConfig(bad_posture_duration=0.5)
        controller = FeedbackController(config=config)
        print("[OK] FeedbackController initialized")
        
        # Test state changes
        controller.update(PostureState.GOOD_POSTURE)
        print("[OK] Updated to GOOD_POSTURE")
        
        status = controller.get_status()
        print(f"[OK] Status: {status}")
        
        return True
    except Exception as e:
        print(f"[ERROR] FeedbackController test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_hardware_interface():
    """Test hardware interface."""
    print("\nTesting HardwareInterface...")
    try:
        from src.feedback import MockHardwareInterface
        
        hardware = MockHardwareInterface()
        print("[OK] MockHardwareInterface initialized")
        
        hardware.activate(0.5)
        print("[OK] Activated with intensity 0.5")
        
        hardware.deactivate()
        print("[OK] Deactivated")
        
        hardware.cleanup()
        print("[OK] Cleaned up")
        
        return True
    except Exception as e:
        print(f"[ERROR] HardwareInterface test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("PostureFix Component Tests")
    print("=" * 60)
    
    results = [
        ("Imports", test_imports()),
        ("PostureAnalyzer", test_posture_analyzer()),
        ("FeedbackController", test_feedback_controller()),
        ("HardwareInterface", test_hardware_interface()),
    ]
    
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for name, passed in results:
        status = "PASS" if passed else "FAIL"
        print(f"{name:.<40} {status}")
    
    all_passed = all(result[1] for result in results)
    
    print("=" * 60)
    if all_passed:
        print("All tests PASSED!")
        return 0
    else:
        print("Some tests FAILED!")
        return 1


if __name__ == '__main__':
    sys.exit(main())
