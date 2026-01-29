"""
PostureFix - Real-time Posture Monitoring and Correction System
Main entry point for the application.
"""

import sys
import argparse
from src.posture_detection_system import PostureDetectionSystem
from src.backend.api import DashboardAPI


def run_detection_only():
    """Run posture detection system without dashboard."""
    print("Starting PostureFix - Detection Mode")
    system = PostureDetectionSystem(camera_id=0, target_fps=20)
    system.run()


def run_with_dashboard():
    """Run posture detection system with Flask dashboard."""
    print("Starting PostureFix - Dashboard Mode")
    
    # Create detection system
    detection_system = PostureDetectionSystem(camera_id=0, target_fps=20)
    
    # Create dashboard API
    dashboard = DashboardAPI(host='127.0.0.1', port=5000)
    dashboard.set_detection_system(detection_system)
    
    # Run Flask in background thread
    print("Starting Flask dashboard at http://127.0.0.1:5000")
    dashboard.run_threaded(debug=False)
    
    # Run detection system in main thread
    detection_system.run()


def main():
    parser = argparse.ArgumentParser(description='PostureFix - Posture Detection System')
    parser.add_argument(
        '--mode',
        choices=['detection', 'dashboard'],
        default='dashboard',
        help='Run mode: detection (local camera only) or dashboard (with web UI)'
    )
    
    args = parser.parse_args()
    
    try:
        if args.mode == 'detection':
            run_detection_only()
        else:
            run_with_dashboard()
    except KeyboardInterrupt:
        print("\nShutting down...")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
