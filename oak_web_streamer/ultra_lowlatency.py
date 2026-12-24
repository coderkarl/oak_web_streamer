"""
Ultra-low-latency streamer optimized for RPi5
Minimizes ROS overhead and uses aggressive optimizations
"""
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CompressedImage
import cv2
import threading
import time
import gc
import numpy as np
from typing import Optional
from cv_bridge import CvBridge


class UltraLowLatencyStreamer(Node):
    """Minimal-overhead image streamer for RPi5"""
    
    def __init__(self):
        super().__init__('ultra_lowlatency_streamer')
        
        # Declare parameters
        self.declare_parameter('rgb_topic', '/oak/rgb/image_raw')
        self.declare_parameter('rgb_quality', 20)
        self.declare_parameter('rgb_width', 160)
        self.declare_parameter('rgb_height', 90)
        self.declare_parameter('web_port', 5000)
        
        # Get parameters
        rgb_topic = self.get_parameter('rgb_topic').value
        self.rgb_quality = self.get_parameter('rgb_quality').value
        self.rgb_width = self.get_parameter('rgb_width').value
        self.rgb_height = self.get_parameter('rgb_height').value
        web_port = self.get_parameter('web_port').value
        
        self.get_logger().info(f"Ultra-low-latency mode: {self.rgb_width}x{self.rgb_height} Q{self.rgb_quality}")
        
        self.bridge = CvBridge()
        self.lock = threading.Lock()
        
        # Single JPEG frame buffer (replace instead of copy)
        self.latest_jpeg = None
        self.frame_count = 0
        
        # Aggressive quality settings
        self.jpeg_params = [cv2.IMWRITE_JPEG_QUALITY, self.rgb_quality]
        
        # Subscribe with tiny queue (drop old frames aggressively)
        from rclpy.qos import QoSProfile, QoSHistoryPolicy, QoSDurabilityPolicy, QoSReliabilityPolicy
        qos = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1,
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            durability=QoSDurabilityPolicy.VOLATILE,
        )
        self.create_subscription(
            Image,
            rgb_topic,
            self.callback,
            qos_profile=qos
        )
        
        self.get_logger().info(f"Subscribed to {rgb_topic} with QoS depth=1 (drop old frames)")
        
        # Start minimal web server
        self.start_web_server(web_port)
    
    def callback(self, msg: Image):
        """Ultra-fast callback - encode and replace immediately"""
        try:
            # Convert to OpenCV
            cv_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
            
            # Resize
            resized = cv2.resize(cv_image, (self.rgb_width, self.rgb_height), interpolation=cv2.INTER_LINEAR)
            
            # Encode
            ret, jpeg = cv2.imencode('.jpg', resized, self.jpeg_params)
            
            if ret:
                with self.lock:
                    self.latest_jpeg = jpeg.tobytes()
                    self.frame_count += 1
            
            # Aggressive cleanup
            del cv_image, resized
            if self.frame_count % 10 == 0:
                gc.collect(0)  # Non-blocking collect
        except Exception as e:
            self.get_logger().error(f"Callback error: {e}")
    
    def get_jpeg(self) -> Optional[bytes]:
        """Get latest JPEG (non-blocking)"""
        with self.lock:
            return self.latest_jpeg
    
    def start_web_server(self, port):
        """Start minimal MJPEG web server"""
        from flask import Flask, Response, render_template
        
        app = Flask(__name__)
        
        @app.route('/')
        def index():
            return f"""
            <html><head><title>OAK-D FPV</title><style>
            body {{ margin: 0; padding: 10px; background: #000; }}
            img {{ width: 100%; height: auto; display: block; }}
            </style></head><body>
            <img src="/stream" alt="Live Stream">
            </body></html>
            """
        
        @app.route('/stream')
        def stream():
            def gen():
                while True:
                    jpeg = self.get_jpeg()
                    if jpeg:
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n'
                               b'Content-length: ' + str(len(jpeg)).encode() + b'\r\n\r\n'
                               + jpeg + b'\r\n')
                    else:
                        time.sleep(0.01)
            
            return Response(gen(), mimetype='multipart/x-mixed-replace; boundary=frame')
        
        def run():
            self.get_logger().info(f"Starting web server on 0.0.0.0:{port}")
            app.run(host='0.0.0.0', port=port, threaded=True, debug=False, use_reloader=False)
        
        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        time.sleep(1)
        self.get_logger().info("Web server started")


def main(args=None):
    rclpy.init(args=args)
    node = UltraLowLatencyStreamer()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
