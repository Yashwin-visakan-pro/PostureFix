from typing import Optional
from abc import ABC, abstractmethod


class HardwareInterface(ABC):
    """
    Abstract interface for hardware feedback devices.
    Allows different implementations (GPIO, sound, vibration, etc).
    """
    
    @abstractmethod
    def activate(self, intensity: float):
        """
        Activate feedback device.
        
        Args:
            intensity: Feedback intensity (0.0 to 1.0)
        """
        pass
    
    @abstractmethod
    def deactivate(self):
        """Deactivate feedback device."""
        pass
    
    @abstractmethod
    def cleanup(self):
        """Clean up resources."""
        pass


class MockHardwareInterface(HardwareInterface):
    """Mock implementation for testing without physical hardware."""
    
    def __init__(self):
        self.is_active = False
        self.current_intensity = 0.0
    
    def activate(self, intensity: float):
        """Activate mock feedback."""
        self.is_active = True
        self.current_intensity = max(0.0, min(1.0, intensity))
        print(f"[FEEDBACK] Activated at intensity {self.current_intensity:.2f}")
    
    def deactivate(self):
        """Deactivate mock feedback."""
        self.is_active = False
        self.current_intensity = 0.0
        print(f"[FEEDBACK] Deactivated")
    
    def cleanup(self):
        """Clean up resources."""
        self.deactivate()


class AudioFeedback(HardwareInterface):
    """Audio feedback implementation using system sounds."""
    
    def __init__(self):
        self.is_active = False
        try:
            import winsound
            self.winsound = winsound
        except ImportError:
            self.winsound = None
    
    def activate(self, intensity: float):
        """Activate audio feedback."""
        if not self.winsound:
            return
        
        self.is_active = True
        intensity = max(0.0, min(1.0, intensity))
        
        # Map intensity to frequency (400-1000 Hz)
        frequency = int(400 + intensity * 600)
        duration = int(100 + intensity * 400)
        
        try:
            self.winsound.Beep(frequency, duration)
        except Exception as e:
            print(f"Audio feedback error: {e}")
    
    def deactivate(self):
        """Deactivate audio feedback."""
        self.is_active = False
    
    def cleanup(self):
        """Clean up resources."""
        self.deactivate()
