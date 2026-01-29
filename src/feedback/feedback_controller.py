from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Callable, Optional
from ..posture_analysis import PostureState


@dataclass
class FeedbackConfig:
    """Configuration for feedback behavior."""
    bad_posture_duration: float = 3.0  # seconds before triggering feedback
    intensity_increase_rate: float = 0.1  # increase per second
    max_intensity: float = 1.0


class FeedbackController:
    """
    Controls feedback triggers based on posture state.
    Manages state persistence and intensity escalation.
    """
    
    def __init__(self, 
                 config: FeedbackConfig = None,
                 feedback_callback: Optional[Callable] = None):
        """
        Initialize feedback controller.
        
        Args:
            config: FeedbackConfig for behavior tuning.
            feedback_callback: Function to call when feedback triggered.
        """
        self.config = config or FeedbackConfig()
        self.feedback_callback = feedback_callback
        
        # State tracking
        self.current_state: Optional[PostureState] = None
        self.state_start_time: Optional[datetime] = None
        self.current_intensity: float = 0.0
        self.is_active: bool = False
    
    def update(self, posture_state: PostureState) -> bool:
        """
        Update feedback state based on posture classification.
        
        Args:
            posture_state: Current PostureState
            
        Returns:
            True if feedback was triggered, False otherwise.
        """
        now = datetime.now()
        feedback_triggered = False
        
        # State change detected
        if posture_state != self.current_state:
            self.current_state = posture_state
            self.state_start_time = now
            self.current_intensity = 0.0
            self.is_active = False
            return False
        
        # Same state - check if we should trigger feedback
        if posture_state == PostureState.GOOD_POSTURE:
            self.is_active = False
            self.current_intensity = 0.0
        else:
            # Bad posture detected
            elapsed = (now - self.state_start_time).total_seconds()
            
            if elapsed >= self.config.bad_posture_duration:
                if not self.is_active:
                    self.is_active = True
                    feedback_triggered = True
                
                # Calculate intensity based on duration
                intensity_increase = (elapsed - self.config.bad_posture_duration) * self.config.intensity_increase_rate
                self.current_intensity = min(
                    self.config.max_intensity,
                    self.config.max_intensity / 2 + intensity_increase
                )
                
                # Trigger callback if provided
                if feedback_triggered and self.feedback_callback:
                    self.feedback_callback(posture_state, self.current_intensity)
        
        return feedback_triggered
    
    def get_status(self) -> dict:
        """
        Get current feedback status.
        
        Returns:
            Dictionary with status information.
        """
        return {
            'state': self.current_state.value if self.current_state else None,
            'is_active': self.is_active,
            'intensity': self.current_intensity,
            'elapsed_time': (datetime.now() - self.state_start_time).total_seconds() 
                           if self.state_start_time else 0.0
        }
    
    def reset(self):
        """Reset feedback controller state."""
        self.current_state = None
        self.state_start_time = None
        self.current_intensity = 0.0
        self.is_active = False
