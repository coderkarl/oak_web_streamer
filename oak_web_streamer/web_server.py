"""
Flask web server for streaming MJPEG video and serving dashboard
"""
from flask import Flask, Response, render_template, jsonify
import threading
import time
from typing import Optional, Callable


class WebServer:
    """Flask-based web server for MJPEG streaming"""
    
    def __init__(self, logger, host='0.0.0.0', port=5000):
        self.logger = logger
        self.host = host
        self.port = port
        self.app = Flask(__name__)
        
        # Callbacks to get frames
        self.rgb_frame_getter: Optional[Callable] = None
        self.depth_frame_getter: Optional[Callable] = None
        self.stats_getter: Optional[Callable] = None
        
        # Setup routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            return render_template('index.html')
        
        @self.app.route('/stream/rgb')
        def stream_rgb():
            return Response(
                self._mjpeg_generator('rgb'),
                mimetype='multipart/x-mixed-replace; boundary=frame'
            )
        
        @self.app.route('/stream/depth')
        def stream_depth():
            return Response(
                self._mjpeg_generator('depth'),
                mimetype='multipart/x-mixed-replace; boundary=frame'
            )
        
        @self.app.route('/api/stats')
        def get_stats():
            if self.stats_getter:
                return jsonify(self.stats_getter())
            return jsonify({'error': 'Stats not available'})
        
        @self.app.route('/api/quality/rgb/<int:quality>')
        def set_rgb_quality(quality):
            # This will be handled by calling node
            return jsonify({'status': 'ok', 'quality': quality})
        
        @self.app.route('/api/quality/depth/<int:quality>')
        def set_depth_quality(quality):
            # This will be handled by calling node
            return jsonify({'status': 'ok', 'quality': quality})
    
    def _mjpeg_generator(self, stream_type: str):
        """Generate MJPEG stream for browser"""
        while True:
            frame_bytes = None
            
            if stream_type == 'rgb' and self.rgb_frame_getter:
                frame_bytes = self.rgb_frame_getter()
            elif stream_type == 'depth' and self.depth_frame_getter:
                frame_bytes = self.depth_frame_getter()
            
            if frame_bytes:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n'
                       b'Content-length: ' + str(len(frame_bytes)).encode() + b'\r\n\r\n'
                       + frame_bytes + b'\r\n')
            else:
                # No frame available yet, wait a bit
                time.sleep(0.1)
    
    def set_frame_getters(self, rgb_getter: Callable, depth_getter: Callable, stats_getter: Callable):
        """Set callbacks to retrieve frames from streamer"""
        self.rgb_frame_getter = rgb_getter
        self.depth_frame_getter = depth_getter
        self.stats_getter = stats_getter
    
    def start(self):
        """Start web server in a background thread"""
        def run_server():
            self.logger.info(f"Starting web server on {self.host}:{self.port}")
            self.app.run(host=self.host, port=self.port, threaded=True, debug=False, use_reloader=False)
        
        thread = threading.Thread(target=run_server, daemon=True)
        thread.start()
        self.logger.info("Web server thread started")
        
        # Give server time to start
        time.sleep(1)
