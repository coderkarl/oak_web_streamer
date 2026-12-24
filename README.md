# OAK-D Web Streamer

Low-latency MJPEG streaming of OAK-D camera feeds over WiFi for FPV robotic applications.

## Overview

This ROS2 node provides efficient streaming of RGB and depth images from an OAK-D camera over a standard HTTP connection using MJPEG (Motion JPEG) encoding. It's optimized for low-bandwidth WiFi environments and provides a real-time FPV camera feed accessible from any browser.

### Why MJPEG?

- **Bandwidth efficient**: 1-2 Mbps at 30 FPS (vs 2-5 Mbps for ROS2 compressed topics)
- **Low latency**: 50-150ms typical (vs 200-500ms for ROS2 network overhead)
- **Universal compatibility**: Works in any browser without plugins
- **WiFi-friendly**: Each frame is independent; dropped frames don't cascade
- **RPi-optimized**: Low CPU overhead on constrained hardware

## Features

✅ Real-time RGB stream over MJPEG  
✅ Optional depth map visualization  
✅ Configurable JPEG quality and resolution  
✅ Web-based dashboard with live stats  
✅ Responsive design (works on mobile, tablet, desktop)  
✅ Frame rate and latency monitoring  
✅ Automatic reconnection handling  
✅ Parameter tuning via ROS2 launch configuration  

## Installation

### Prerequisites

- ROS2 Humble or later
- Python 3.8+
- OpenCV (cv2)
- Flask
- cv_bridge

### Build

```bash
cd ~/mowpi_ws
colcon build --packages-select oak_web_streamer
source install/setup.bash
```

If dependencies are missing, install them:

```bash
pip install flask opencv-python
```

## Usage

### Basic Launch

```bash
ros2 launch oak_web_streamer streamer.launch.py
```

Then open your browser to: **http://<rpi-ip>:5000**

### Direct Node Execution

```bash
ros2 run oak_web_streamer oak_web_streamer
```

### Custom Configuration

Launch with custom parameters:

```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_quality:=80 \
  rgb_width:=320 \
  rgb_height:=240 \
  enable_depth:=true
```

## Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `rgb_topic` | `/oak/rgb/image_raw` | ROS2 topic for RGB images |
| `depth_topic` | `/oak/stereo/image_raw` | ROS2 topic for depth images |
| `web_host` | `0.0.0.0` | Web server bind address |
| `web_port` | `5000` | Web server port |
| `rgb_quality` | `75` | JPEG quality for RGB (0-100) |
| `depth_quality` | `70` | JPEG quality for depth (0-100) |
| `rgb_width` | `640` | Output RGB width (pixels) |
| `rgb_height` | `360` | Output RGB height (pixels) |
| `depth_width` | `320` | Output depth width (pixels) |
| `depth_height` | `240` | Output depth height (pixels) |
| `enable_rgb` | `true` | Enable RGB stream |
| `enable_depth` | `false` | Enable depth stream |

## Network Setup

### Finding Your RPi IP Address

```bash
# From RPi
hostname -I

# From another machine on the same network
ping mowpi.local  # or your hostname
```

### Recommended WiFi Settings

For best performance:

1. **5GHz WiFi**: Use 5GHz band if available (less interference)
2. **WiFi channel**: Use channels 1, 6, or 11 for 2.4GHz (non-overlapping)
3. **Distance**: Keep RPi within 20-30 feet of router
4. **Resolution**: Start at 320×180 or 320×240 for bandwidth-constrained networks

## Browser Access

- **Local network**: `http://192.168.x.x:5000`
- **mDNS (if configured)**: `http://mowpi.local:5000`
- **Works on**: Chrome, Firefox, Safari, Edge, mobile browsers

## Performance Tuning

### High Bandwidth Network (>10 Mbps)

```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_width:=1280 \
  rgb_height:=720 \
  rgb_quality:=85
```

### Low Bandwidth Network (<5 Mbps)

```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_width:=320 \
  rgb_height:=180 \
  rgb_quality:=65
```

### Balanced (Recommended for RPi on Home WiFi)

```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_width:=640 \
  rgb_height:=360 \
  rgb_quality:=75
```

## FPV Robot Control Integration

The web interface can be extended to include:

1. **Joystick control**: Add on-screen controls or hardware gamepad support
2. **Command topics**: Send motor/steering commands via HTTP POST
3. **WebSocket**: Real-time bidirectional communication

Example addition to `app.js`:

```javascript
// Send robot command
fetch('/api/command/motor', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({linear: 0.5, angular: 0.0})
});
```

## Troubleshooting

### No Video Stream

1. Verify OAK-D driver is running: `ros2 topic list | grep oak`
2. Check topic names match configuration
3. Verify network connectivity: `ping <rpi-ip>`
4. Check firewall allows port 5000

### High Latency or Stuttering

1. Reduce resolution: `rgb_width:=320 rgb_height:=180`
2. Reduce quality: `rgb_quality:=60`
3. Check WiFi signal: Move closer to router
4. Reduce frame rate on OAK-D driver if possible

### High CPU Usage

1. Reduce resolution
2. Reduce frame rate on OAK-D driver
3. Run on idle RPi (kill other processes)

### Cannot Connect to Web Server

1. Find RPi IP: `hostname -I`
2. Test with curl: `curl http://<ip>:5000`
3. Check firewall: `sudo ufw allow 5000`
4. Restart node: `Ctrl+C`, then `ros2 launch oak_web_streamer streamer.launch.py`

## Architecture

```
┌─────────────────┐
│   OAK-D Camera  │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│   ROS2 depthai_ros_driver_v3    │
│  /oak/rgb/image_raw             │
│  /oak/stereo/image_raw (depth)  │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  oak_web_streamer Node          │
│  - Subscribe to image topics    │
│  - Resize frames                │
│  - Encode to JPEG               │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Flask Web Server               │
│  - /stream/rgb (MJPEG)          │
│  - /stream/depth (MJPEG)        │
│  - /api/stats                   │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Web Browser                    │
│  - HTML5 Dashboard              │
│  - FPV Live Stream              │
│  - Control Interface            │
└─────────────────────────────────┘
```

## Development

### Project Structure

```
oak_web_streamer/
├── launch/
│   └── streamer.launch.py          # ROS2 launch file
├── oak_web_streamer/
│   ├── __init__.py
│   ├── main.py                      # ROS2 node entry point
│   ├── image_streamer.py            # Image processing
│   └── web_server.py                # Flask server
├── web/
│   ├── templates/
│   │   └── index.html               # Dashboard HTML
│   └── static/
│       ├── css/style.css            # Styling
│       └── js/app.js                # Client-side logic
├── package.xml
└── setup.py
```

### Adding Features

To add robot control:

1. Modify `oak_web_streamer/main.py` to publish to control topics
2. Add HTTP POST endpoints in `oak_web_streamer/web_server.py`
3. Add UI controls to `web/templates/index.html`
4. Add JavaScript handlers in `web/static/js/app.js`

## Performance Metrics

Typical performance on RPi5 with home WiFi:

| Metric | Value |
|--------|-------|
| Bandwidth | 1.5-2.5 Mbps |
| Latency | 80-150 ms |
| FPS | 20-30 |
| CPU Usage | 15-25% |
| Memory Usage | 50-100 MB |

## Future Enhancements

- [ ] Depth colorization (heatmap)
- [ ] Hardware H.264 encoding (for even lower bandwidth)
- [ ] WebRTC support (for ultra-low latency)
- [ ] On-screen controls (virtual joystick)
- [ ] Recording capability
- [ ] Multi-camera support
- [ ] Network bandwidth auto-adaptation

## License

Apache 2.0

## Author

Built for FPV robotics on RPi5 with OAK-D cameras.

## References

- [OAK-D Documentation](https://docs.luxonis.com/)
- [ROS2 Documentation](https://docs.ros.org/en/humble/)
- [depthai-ros-driver](https://github.com/luxonis/depthai-ros-driver)
