from flask import Flask, jsonify, request
from datetime import datetime
from typing import Optional
import threading
from src.posture_detection_system import PostureDetectionSystem


class DashboardAPI:
    """Flask API for dashboard communication."""
    
    def __init__(self, host='127.0.0.1', port=5000):
        self.app = Flask(__name__)
        self.host = host
        self.port = port
        
        # Detection system (initially None, will be set externally)
        self.detection_system: Optional[PostureDetectionSystem] = None
        
        # Session data storage
        self.session_data = {
            'current_frame': None,
            'latest_metrics': None,
            'feedback_status': None,
            'session_stats': {}
        }
        
        self._setup_routes()
    
    def _setup_routes(self):
        """Set up Flask routes."""
        
        @self.app.route('/health', methods=['GET'])
        def health():
            return jsonify({'status': 'ok'}), 200
        
        @self.app.route('/api/posture/current', methods=['GET'])
        def get_current_posture():
            """Get current posture status."""
            if not self.detection_system:
                return jsonify({'error': 'Detection system not initialized'}), 503
            
            return jsonify({
                'timestamp': datetime.now().isoformat(),
                'metrics': self._serialize_metrics(),
                'feedback': self.detection_system.feedback_controller.get_status(),
                'session': self.detection_system.session_data
            }), 200
        
        @self.app.route('/api/posture/update', methods=['POST'])
        def update_posture():
            """Receive posture update (for future integration)."""
            data = request.get_json()
            
            # Store the update
            self.session_data['latest_metrics'] = data
            
            return jsonify({'status': 'received'}), 200
        
        @self.app.route('/api/session/stats', methods=['GET'])
        def get_session_stats():
            """Get session statistics."""
            if not self.detection_system:
                return jsonify({'error': 'Detection system not initialized'}), 503
            
            stats = self.detection_system.session_data
            total_time = stats['good_posture_time'] + stats['bad_posture_time']
            
            return jsonify({
                'start_time': stats['start_time'],
                'total_frames': stats['total_frames'],
                'good_posture_time': stats['good_posture_time'],
                'bad_posture_time': stats['bad_posture_time'],
                'total_time': total_time,
                'good_posture_percentage': (stats['good_posture_time'] / total_time * 100) if total_time > 0 else 0
            }), 200
        
        @self.app.route('/api/config/thresholds', methods=['GET'])
        def get_thresholds():
            """Get current posture thresholds."""
            if not self.detection_system:
                return jsonify({'error': 'Detection system not initialized'}), 503
            
            analyzer = self.detection_system.posture_analyzer
            return jsonify({
                'torso_angle_threshold': analyzer.torso_angle_threshold,
                'shoulder_diff_threshold': analyzer.shoulder_diff_threshold
            }), 200
        
        @self.app.route('/api/config/thresholds', methods=['POST'])
        def update_thresholds():
            """Update posture thresholds."""
            if not self.detection_system:
                return jsonify({'error': 'Detection system not initialized'}), 503
            
            data = request.get_json()
            analyzer = self.detection_system.posture_analyzer
            
            analyzer.update_thresholds(
                torso_angle=data.get('torso_angle_threshold'),
                shoulder_diff=data.get('shoulder_diff_threshold')
            )
            
            return jsonify({'status': 'updated'}), 200
        
        @self.app.route('/api/config/feedback', methods=['GET'])
        def get_feedback_config():
            """Get feedback configuration."""
            if not self.detection_system:
                return jsonify({'error': 'Detection system not initialized'}), 503
            
            config = self.detection_system.feedback_controller.config
            return jsonify({
                'bad_posture_duration': config.bad_posture_duration,
                'intensity_increase_rate': config.intensity_increase_rate,
                'max_intensity': config.max_intensity
            }), 200
    
    def _serialize_metrics(self):
        """Serialize metrics to JSON-friendly format."""
        if not self.detection_system or not self.detection_system.session_data['detections']:
            return None
        
        latest = self.detection_system.session_data['detections'][-1]
        return {
            'timestamp': latest['timestamp'],
            'state': latest['state'],
            'torso_angle': latest['torso_angle'],
            'shoulder_difference': latest['shoulder_difference']
        }
    
    def set_detection_system(self, system: PostureDetectionSystem):
        """Set the detection system instance."""
        self.detection_system = system
    
    def run(self, debug=False):
        """Run the Flask server."""
        self.app.run(host=self.host, port=self.port, debug=debug, threaded=True)
    
    def run_threaded(self, debug=False):
        """Run the Flask server in a background thread."""
        thread = threading.Thread(
            target=lambda: self.app.run(host=self.host, port=self.port, debug=debug, use_reloader=False),
            daemon=True
        )
        thread.start()
        return thread
