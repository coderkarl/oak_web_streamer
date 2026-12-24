# OAK-D Pro Efficient Streaming Solution for RPi5

## Problem Analysis
- ROS2 compressed topics over WiFi are bandwidth-intensive and high-latency
- Real-time FPV requires low-latency, efficient image delivery
- RPi5 has limited WiFi bandwidth (typical ~30-50 Mbps with interference)

## Solution Architecture

### Core Concept: MJPEG Streaming Server
Stream motion JPEG frames over HTTP—proven to be efficient, low-latency, and works in any browser without additional plugins.

### Components

#### 1. **ROS2 Node: `oak_web_streamer.py`**
- Subscribes to `/oak/rgb/image_raw` and `/oak/stereo/image_raw` (raw, not compressed)
- Processes frames:
  - Resize (e.g., 1280×720 → 640×360 or 320×180)
  - Convert to JPEG with configurable quality (60-80% typically good for FPV)
  - Optional: resize depth to 8-bit grayscale for smaller file size
- Stores latest frame in shared memory or queue
- Publish to web server via local IPC

#### 2. **Web Server: Flask + Streaming Endpoint**
- Lightweight Python Flask app running on RPi5
- HTTP endpoint `/stream/rgb` returns MJPEG stream
- HTTP endpoint `/stream/depth` returns MJPEG stream (optional)
- HTTP endpoint `/` serves static HTML dashboard
- Runs on localhost:5000 or similar (accessible over LAN)

#### 3. **Web Client: HTML5 Dashboard**
- Displays live image streams in `<img>` tags or canvas
- Responsive UI for mobile/tablet viewing
- Optional: on-screen controls for robot commands (via ROS2 pub)
- Simple, lightweight—works on mobile browsers

### Technology Stack
- **Image Capture**: Python + cv2 (OpenCV)
- **ROS2 Bridge**: rclpy for subscription to image topics
- **Web Server**: Flask (lightweight, good for RPi)
- **Image Streaming**: MJPEG over HTTP
- **Client**: HTML5 + vanilla JavaScript (no heavy frameworks)

### Bandwidth Comparison

| Method | Bandwidth (est.) | Latency | Notes |
|--------|------------------|---------|-------|
| ROS2 `/compressed` | 2-5 Mbps | 200-500ms | Network overhead, compression delay |
| MJPEG @ 30fps, 320×180, 70% JPEG quality | 1-2 Mbps | 50-150ms | Efficient, proven |
| MJPEG @ 30fps, 640×360, 80% JPEG quality | 2-4 Mbps | 50-150ms | Better quality, still efficient |

### Implementation Steps

1. **Phase 1: Basic Setup**
   - Create `oak_web_streamer` ROS2 node
   - Implement image capture + JPEG encoding
   - Create Flask app with `/stream/rgb` endpoint
   - Create basic HTML5 dashboard

2. **Phase 2: Optimization**
   - Tune JPEG quality and resolution for your network
   - Add frame rate control (e.g., 15-30 fps)
   - Implement depth stream if needed
   - Add latency monitoring

3. **Phase 3: Remote Control (Optional)**
   - Add WebSocket or HTTP POST endpoints for robot commands
   - Integrate with existing control stack
   - Add on-screen joystick/buttons

4. **Phase 4: Polish**
   - Add connection status indicators
   - Implement graceful degradation (lower quality on poor connection)
   - Performance profiling and optimization
   - Systemd service for auto-startup

### Advantages
- ✅ **Efficient**: MJPEG is proven for bandwidth-constrained environments
- ✅ **Low-latency**: Much faster than ROS2 message delivery over network
- ✅ **Universal client**: Works in any browser (mobile, desktop, tablet)
- ✅ **Scalable**: Easy to add multiple streams or features
- ✅ **Robust**: HTTP is stateless; works well with WiFi dropout recovery
- ✅ **RPi-friendly**: Low CPU overhead on RPi5

### Alternative Approaches (Not Recommended)

| Approach | Pros | Cons |
|----------|------|------|
| WebRTC/WHIP | Very low latency | Complex setup, higher CPU on RPi |
| H.264 streaming | High compression | Needs browser codec support, more complex |
| Raw ROS2 (DDS tuning) | Native ROS | Still network-heavy, complex tuning |
| gRPC video service | Modern | Overkill for FPV, more complex |

**Recommendation**: MJPEG is the sweet spot for RPi5 + WiFi + FPV.

---

## Example Directory Structure

```
mowpi_ws/
├── src/
│   └── oak_web_streamer/
│       ├── package.xml
│       ├── setup.py
│       ├── oak_web_streamer/
│       │   ├── __init__.py
│       │   ├── image_node.py        # ROS2 node: capture + encode
│       │   ├── flask_server.py      # Web server
│       │   └── utils.py              # Helper functions
│       └── web/
│           ├── templates/
│           │   └── index.html        # Dashboard
│           └── static/
│               ├── css/
│               │   └── style.css
│               └── js/
│                   └── app.js
└── STREAMING_PLAN.md
```

## Success Criteria
- [ ] Stable 20-30 FPS stream at 320×180 resolution
- [ ] Latency < 200ms (measured browser display)
- [ ] Bandwidth < 2 Mbps sustained
- [ ] Works over RPi5's WiFi on home network
- [ ] Accessible from phone/tablet browser
- [ ] Can drive robot with live FPV feedback

## Next Steps
1. Confirm you want to proceed with MJPEG approach
2. Create the ROS2 node structure
3. Implement image subscription + JPEG encoding
4. Build Flask server + HTML dashboard
5. Test and optimize
