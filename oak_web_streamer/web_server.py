"""
Flask web server for streaming MJPEG video and serving dashboard
"""
from flask import Flask, Response, render_template, jsonify
import threading
import time
import os
import gc
from typing import Optional, Callable


class WebServer:
    """Flask-based web server for MJPEG streaming"""
    
    def __init__(self, logger, host='0.0.0.0', port=5000):
        self.logger = logger
        self.host = host
        self.port = port
        
        # Determine template and static folder paths
        # When deployed via ROS2 colcon, these are in share/oak_web_streamer
        base_dir = os.path.dirname(os.path.abspath(__file__))
        template_dir = None
        static_dir = None
        
        # Try different possible locations based on where code is running from
        
        # Location 1: In source tree (development)
        potential_template = os.path.join(base_dir, '..', 'web', 'templates')
        if os.path.exists(potential_template):
            template_dir = os.path.abspath(potential_template)
            static_dir = os.path.abspath(os.path.join(base_dir, '..', 'web', 'static'))
        
        # Location 2: Installed in site-packages - check relative to the oak_web_streamer package
        if not template_dir:
            # From site-packages/oak_web_streamer, go up to find share
            # site-packages/oak_web_streamer -> site-packages -> dist-packages -> ... -> install/share
            # Try looking in common install locations
            potential_paths = [
                '/home/karl/mowpi_ws/install/oak_web_streamer/share/oak_web_streamer/web/templates',
                os.path.expanduser('~/.local/share/oak_web_streamer/web/templates'),
                '/opt/ros/jazzy/share/oak_web_streamer/web/templates',
            ]
            for potential_template in potential_paths:
                if os.path.exists(potential_template):
                    template_dir = potential_template
                    static_dir = os.path.join(os.path.dirname(potential_template), 'static')
                    break
        
        self.logger.info(f"Template dir: {template_dir}")
        self.logger.info(f"Static dir: {static_dir}")
        
        self.app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
        
        # Set limits and streaming parameters
        self.app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
        self.app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

        
        # Callbacks to get frames
        self.rgb_frame_getter: Optional[Callable] = None
        self.depth_frame_getter: Optional[Callable] = None
        self.stats_getter: Optional[Callable] = None
        self.config_getter: Optional[Callable] = None
        
        # Active stream count for monitoring
        self.active_streams = 0
        self.stream_lock = threading.Lock()
        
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
                stats = self.stats_getter()
                stats['active_streams'] = self.active_streams
                return jsonify(stats)
            return jsonify({'error': 'Stats not available'})
        
        @self.app.route('/api/config')
        def get_config():
            # Return current configuration for web UI initialization
            if self.config_getter:
                return jsonify(self.config_getter())
            return jsonify({'rgb_quality': 75, 'depth_quality': 70})
        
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
        with self.stream_lock:
            self.active_streams += 1
        
        frame_count = 0
        try:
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
                    frame_count += 1
                    # Periodically garbage collect to prevent memory buildup
                    if frame_count % 100 == 0:
                        gc.collect()
                else:
                    # No frame available yet, wait a bit
                    time.sleep(0.05)
        except GeneratorExit:
            # Client disconnected
            pass
        except Exception as e:
            self.logger.error(f"Error in MJPEG generator: {e}")
        finally:
            with self.stream_lock:
                self.active_streams = max(0, self.active_streams - 1)
            self.logger.debug(f"Stream {stream_type} ended, delivered {frame_count} frames")
    
    def set_frame_getters(self, rgb_getter: Callable, depth_getter: Callable, stats_getter: Callable, config_getter: Callable = None):
        """Set callbacks to retrieve frames from streamer"""
        self.rgb_frame_getter = rgb_getter
        self.depth_frame_getter = depth_getter
        self.stats_getter = stats_getter
        self.config_getter = config_getter
    
    def start(self):
        """Start web server in a background thread"""
        def run_server():
            self.logger.info(f"Starting web server on {self.host}:{self.port}")
            # Use threaded mode to handle multiple connections
            # Disable debugger and auto-reloader
            self.app.run(
                host=self.host,
                port=self.port,
                threaded=True,
                debug=False,
                use_reloader=False
            )
        
        thread = threading.Thread(target=run_server, daemon=True)
        thread.start()
        self.logger.info("Web server thread started")
        
        # Give server time to start
        time.sleep(1)
    
    def stop(self):
        """Stop the web server"""
        # Flask running in daemon thread will stop when main thread exits
        pass


