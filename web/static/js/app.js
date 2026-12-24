/* OAK-D FPV Streamer JavaScript */

class StreamStats {
    constructor() {
        this.frameTimestamps = [];
        this.lastStatsUpdate = Date.now();
        this.fps = 0;
    }

    recordFrame() {
        const now = Date.now();
        this.frameTimestamps.push(now);
        
        // Keep only last 60 frames for FPS calculation
        if (this.frameTimestamps.length > 60) {
            this.frameTimestamps.shift();
        }
        
        // Update stats every 1 second
        if (now - this.lastStatsUpdate >= 1000) {
            this.calculateFps();
            this.lastStatsUpdate = now;
        }
    }

    calculateFps() {
        if (this.frameTimestamps.length < 2) {
            this.fps = 0;
            return;
        }

        const timeDiff = this.frameTimestamps[this.frameTimestamps.length - 1] - this.frameTimestamps[0];
        this.fps = Math.round((this.frameTimestamps.length * 1000) / timeDiff);
    }

    getFps() {
        return this.fps;
    }
}

class StreamManager {
    constructor() {
        this.rgbStats = new StreamStats();
        this.depthStats = new StreamStats();
        this.isConnected = false;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;

        this.initializeElements();
        this.setupEventListeners();
        this.startUpdateLoops();
    }

    initializeElements() {
        this.rgbStream = document.getElementById('rgb-stream');
        this.depthStream = document.getElementById('depth-stream');
        this.depthContainer = document.getElementById('depth-container');
        
        this.rgbQualitySlider = document.getElementById('rgb-quality');
        this.rgbQualityDisplay = document.getElementById('rgb-quality-display');
        
        this.depthQualitySlider = document.getElementById('depth-quality');
        this.depthQualityDisplay = document.getElementById('depth-quality-display');
        
        this.enableRgbCheckbox = document.getElementById('enable-rgb');
        this.enableDepthCheckbox = document.getElementById('enable-depth');
        
        this.targetFpsSelect = document.getElementById('target-fps');
        
        this.statusIndicator = document.getElementById('status');
        this.fpsDisplay = document.getElementById('fps-display');
        this.latencyDisplay = document.getElementById('latency-display');
        
        this.statRgbFrames = document.getElementById('stat-rgb-frames');
        this.statDepthFrames = document.getElementById('stat-depth-frames');
        this.statConnection = document.getElementById('stat-connection');
        
        // Load config from server
        this.loadConfig();
    }

    loadConfig() {
        fetch('/api/config')
            .then(response => response.json())
            .then(config => {
                console.log('Config loaded:', config);
                // Initialize sliders and toggles with server values
                this.rgbQualitySlider.value = config.rgb_quality || 75;
                this.rgbQualityDisplay.textContent = this.rgbQualitySlider.value + '%';
                
                this.depthQualitySlider.value = config.depth_quality || 70;
                this.depthQualityDisplay.textContent = this.depthQualitySlider.value + '%';
                
                this.enableRgbCheckbox.checked = config.enable_rgb !== false;
                this.enableDepthCheckbox.checked = config.enable_depth === true;
                
                // Show/hide depth container based on config
                if (config.enable_depth) {
                    this.depthContainer.style.display = 'flex';
                } else {
                    this.depthContainer.style.display = 'none';
                }
            })
            .catch(err => console.error('Failed to load config:', err));
    }

    setupEventListeners() {
        // Quality sliders
        this.rgbQualitySlider.addEventListener('input', (e) => {
            this.rgbQualityDisplay.textContent = e.target.value + '%';
            this.updateRgbQuality(e.target.value);
        });

        this.depthQualitySlider.addEventListener('input', (e) => {
            this.depthQualityDisplay.textContent = e.target.value + '%';
            this.updateDepthQuality(e.target.value);
        });

        // Stream toggles
        this.enableRgbCheckbox.addEventListener('change', (e) => {
            if (!e.target.checked) {
                this.rgbStream.style.display = 'none';
            } else {
                this.rgbStream.style.display = 'block';
            }
        });

        this.enableDepthCheckbox.addEventListener('change', (e) => {
            if (e.target.checked) {
                this.depthContainer.style.display = 'flex';
            } else {
                this.depthContainer.style.display = 'none';
            }
        });

        // Frame load handlers for latency tracking
        this.rgbStream.addEventListener('load', () => {
            this.rgbStats.recordFrame();
            this.checkConnection();
        });

        this.depthStream.addEventListener('load', () => {
            this.depthStats.recordFrame();
        });

        // Connection error handling
        this.rgbStream.addEventListener('error', () => {
            console.error('RGB stream error');
        });

        this.depthStream.addEventListener('error', () => {
            console.error('Depth stream error');
        });
    }

    startUpdateLoops() {
        // Update stats display every 1 second
        setInterval(() => {
            this.updateStatsDisplay();
        }, 1000);

        // Fetch server stats every 5 seconds
        setInterval(() => {
            this.fetchServerStats();
        }, 5000);
    }

    updateStatsDisplay() {
        const rgbFps = this.rgbStats.getFps();
        this.fpsDisplay.textContent = `FPS: ${rgbFps}`;

        const connectionStatus = this.isConnected ? '✓ Connected' : '✗ Disconnected';
        this.statConnection.textContent = connectionStatus;
        
        if (this.isConnected) {
            this.statusIndicator.classList.add('connected');
        } else {
            this.statusIndicator.classList.remove('connected');
        }
    }

    fetchServerStats() {
        fetch('/api/stats')
            .then(response => response.json())
            .then(data => {
                this.statRgbFrames.textContent = data.rgb_frames || 0;
                this.statDepthFrames.textContent = data.depth_frames || 0;
            })
            .catch(err => console.error('Failed to fetch stats:', err));
    }

    checkConnection() {
        this.isConnected = true;
        this.reconnectAttempts = 0;
    }

    updateRgbQuality(quality) {
        // Could be extended to send to server
        console.log('RGB quality set to:', quality);
    }

    updateDepthQuality(quality) {
        // Could be extended to send to server
        console.log('Depth quality set to:', quality);
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    console.log('Initializing OAK-D FPV Streamer...');
    const manager = new StreamManager();
    console.log('Stream manager initialized');
});
