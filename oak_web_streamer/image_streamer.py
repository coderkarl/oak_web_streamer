"""
Image streamer module for capturing and encoding frames to JPEG
"""
import cv2
import threading
import gc
import numpy as np
from typing import Optional
from sensor_msgs.msg import Image, CompressedImage
from cv_bridge import CvBridge


class ImageStreamer:
    """Handles image subscription and JPEG encoding for streaming"""
    
    def __init__(self, logger):
        self.logger = logger
        self.bridge = CvBridge()
        self.lock = threading.Lock()
        
        # Store latest frames - use minimal memory
        self.latest_rgb_frame = None
        self.latest_depth_frame = None
        self.latest_rgb_jpeg = None
        self.latest_depth_jpeg = None
        self.rgb_callback_count = 0
        self.depth_callback_count = 0
        
        # Streaming parameters
        self.rgb_quality = 75  # JPEG quality (0-100)
        self.depth_quality = 70
        self.rgb_target_width = 640
        self.rgb_target_height = 360
        self.depth_target_width = 320
        self.depth_target_height = 240
        
        # Frame skipping for latency reduction
        # frame_skip = N means process 1 frame, skip N frames
        # E.g., frame_skip=2 -> process every 3rd frame (1 out of 3)
        self.frame_skip = 0
        self.rgb_frame_counter = 0
        self.depth_frame_counter = 0
    
    def rgb_callback(self, msg: Image):
        """Callback for RGB image subscription"""
        try:
            self.rgb_frame_counter += 1
            
            # Skip frames if frame_skip is set
            if self.frame_skip > 0 and (self.rgb_frame_counter % (self.frame_skip + 1)) != 0:
                return
            
            # Convert ROS image to OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
            
            # Resize for streaming efficiency
            resized = cv2.resize(cv_image, (self.rgb_target_width, self.rgb_target_height))
            
            # Encode to JPEG immediately
            ret, jpeg = cv2.imencode('.jpg', resized, [cv2.IMWRITE_JPEG_QUALITY, self.rgb_quality])
            if ret:
                with self.lock:
                    self.latest_rgb_jpeg = jpeg.tobytes()
                    self.rgb_callback_count += 1
                    # Don't keep the frame, only the JPEG
                    self.latest_rgb_frame = None
            
            # Clean up
            del cv_image
            del resized
            gc.collect()
                
        except Exception as e:
            self.logger.error(f"Error in RGB callback: {e}")
    
    def depth_callback(self, msg):
        """Callback for depth image subscription (handles both raw Image and CompressedImage)"""
        try:
            self.depth_frame_counter += 1
            
            # Skip frames if frame_skip is set
            if self.frame_skip > 0 and (self.depth_frame_counter % (self.frame_skip + 1)) != 0:
                return
            
            # Handle both raw and compressed depth formats
            if isinstance(msg, CompressedImage):
                # Compressed depth format (compressedDepth)
                # Format: 12 bytes of metadata + PNG data
                # The first 12 bytes contain image dimensions and other metadata
                depth_data = np.frombuffer(msg.data, dtype=np.uint8)[12:]
                cv_image = cv2.imdecode(depth_data, cv2.IMREAD_ANYDEPTH)
            else:
                # Raw depth image
                cv_image = self.bridge.imgmsg_to_cv2(msg)
            
            if cv_image is None or cv_image.size == 0:
                return
            
            # Normalize depth to 0-255 for 8-bit grayscale
            # Typical depth range is 0-5000mm, adjust as needed
            depth_normalized = cv2.normalize(cv_image, None, 0, 255, cv2.NORM_MINMAX, dtype=cv2.CV_8U)
            
            # Resize for streaming efficiency
            resized = cv2.resize(depth_normalized, (self.depth_target_width, self.depth_target_height))
            
            # Encode to JPEG immediately
            ret, jpeg = cv2.imencode('.jpg', resized, [cv2.IMWRITE_JPEG_QUALITY, self.depth_quality])
            if ret:
                with self.lock:
                    self.latest_depth_jpeg = jpeg.tobytes()
                    self.depth_callback_count += 1
                    # Don't keep the frame, only the JPEG
                    self.latest_depth_frame = None
            
            # Clean up
            del cv_image
            del depth_normalized
            del resized
            gc.collect()
                
        except Exception as e:
            self.logger.error(f"Error in depth callback: {e}")
    
    def get_rgb_jpeg(self) -> Optional[bytes]:
        """Get latest RGB frame as JPEG bytes"""
        with self.lock:
            if self.latest_rgb_jpeg is None:
                return None
            return self.latest_rgb_jpeg
    
    def get_depth_jpeg(self) -> Optional[bytes]:
        """Get latest depth frame as JPEG bytes"""
        with self.lock:
            if self.latest_depth_jpeg is None:
                return None
            return self.latest_depth_jpeg
    
    def set_rgb_quality(self, quality: int):
        """Set RGB JPEG quality (0-100)"""
        self.rgb_quality = max(0, min(100, quality))
    
    def set_depth_quality(self, quality: int):
        """Set depth JPEG quality (0-100)"""
        self.depth_quality = max(0, min(100, quality))
    
    def set_frame_skip(self, skip: int):
        """Set frame skip (N means skip N frames between each processed frame)"""
        self.frame_skip = max(0, skip)
    
    def get_stats(self) -> dict:
        """Get streaming statistics"""
        with self.lock:
            return {
                'rgb_frames': self.rgb_callback_count,
                'depth_frames': self.depth_callback_count,
                'has_rgb': self.latest_rgb_jpeg is not None,
                'has_depth': self.latest_depth_jpeg is not None,
            }

