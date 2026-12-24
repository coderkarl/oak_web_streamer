"""
Image streamer module for capturing and encoding frames to JPEG
"""
import cv2
import threading
from typing import Optional
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class ImageStreamer:
    """Handles image subscription and JPEG encoding for streaming"""
    
    def __init__(self, logger):
        self.logger = logger
        self.bridge = CvBridge()
        self.lock = threading.Lock()
        
        # Store latest frames
        self.latest_rgb_frame = None
        self.latest_depth_frame = None
        self.rgb_callback_count = 0
        self.depth_callback_count = 0
        
        # Streaming parameters
        self.rgb_quality = 75  # JPEG quality (0-100)
        self.depth_quality = 70
        self.rgb_target_width = 640
        self.rgb_target_height = 360
        self.depth_target_width = 320
        self.depth_target_height = 240
    
    def rgb_callback(self, msg: Image):
        """Callback for RGB image subscription"""
        try:
            # Convert ROS image to OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
            
            # Resize for streaming efficiency
            resized = cv2.resize(cv_image, (self.rgb_target_width, self.rgb_target_height))
            
            with self.lock:
                self.latest_rgb_frame = resized
                self.rgb_callback_count += 1
                
        except Exception as e:
            self.logger.error(f"Error in RGB callback: {e}")
    
    def depth_callback(self, msg: Image):
        """Callback for depth image subscription"""
        try:
            # Convert ROS image to OpenCV (depth is typically uint16)
            cv_image = self.bridge.imgmsg_to_cv2(msg)
            
            # Normalize depth to 0-255 for 8-bit grayscale
            # Typical depth range is 0-5000mm, adjust as needed
            depth_normalized = cv2.normalize(cv_image, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
            
            # Resize for streaming efficiency
            resized = cv2.resize(depth_normalized, (self.depth_target_width, self.depth_target_height))
            
            with self.lock:
                self.latest_depth_frame = resized
                self.depth_callback_count += 1
                
        except Exception as e:
            self.logger.error(f"Error in depth callback: {e}")
    
    def get_rgb_jpeg(self) -> Optional[bytes]:
        """Get latest RGB frame as JPEG bytes"""
        with self.lock:
            if self.latest_rgb_frame is None:
                return None
            frame = self.latest_rgb_frame.copy()
        
        # Encode to JPEG
        ret, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, self.rgb_quality])
        if ret:
            return jpeg.tobytes()
        return None
    
    def get_depth_jpeg(self) -> Optional[bytes]:
        """Get latest depth frame as JPEG bytes"""
        with self.lock:
            if self.latest_depth_frame is None:
                return None
            frame = self.latest_depth_frame.copy()
        
        # Encode to JPEG
        ret, jpeg = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, self.depth_quality])
        if ret:
            return jpeg.tobytes()
        return None
    
    def set_rgb_quality(self, quality: int):
        """Set RGB JPEG quality (0-100)"""
        self.rgb_quality = max(0, min(100, quality))
    
    def set_depth_quality(self, quality: int):
        """Set depth JPEG quality (0-100)"""
        self.depth_quality = max(0, min(100, quality))
    
    def get_stats(self) -> dict:
        """Get streaming statistics"""
        with self.lock:
            return {
                'rgb_frames': self.rgb_callback_count,
                'depth_frames': self.depth_callback_count,
                'has_rgb': self.latest_rgb_frame is not None,
                'has_depth': self.latest_depth_frame is not None,
            }
