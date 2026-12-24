# OAK-D Web Streamer - Launch Files Guide

This document describes all available launch configurations for the OAK-D Web Streamer.

## Overview

The oak_web_streamer package provides multiple launch file configurations optimized for different network conditions and use cases. Each launch file sets parameters for image quality, resolution, and stream options.

## Available Launch Files

### 1. **streamer.launch.py** (Default - Recommended)

**Use Case:** Home WiFi with moderate bandwidth (1-2 Mbps)

**Launch Command:**
```bash
ros2 launch oak_web_streamer streamer.launch.py
```

**Configuration:**
- RGB: 640×360 @ 75% quality
- Depth: 320×240 @ 70% quality (disabled by default)
- Target Bandwidth: 1.5-2 Mbps
- Target FPS: 25-30
- Latency: 50-200ms
- CPU Usage: 15-25% on RPi5

**Use When:**
- General FPV teleoperation
- Testing the system for the first time
- Balanced quality and bandwidth
- Running on standard home WiFi

---

### 2. **streamer_lowbandwidth.launch.py**

**Use Case:** Limited WiFi, cellular tethering, or long-distance operation

**Launch Command:**
```bash
ros2 launch oak_web_streamer streamer_lowbandwidth.launch.py
```

**Configuration:**
- RGB: 320×180 @ 60% quality
- Depth: 160×120 @ 50% quality (disabled by default)
- Target Bandwidth: 0.8-1.2 Mbps
- Target FPS: 15-20
- Latency: 30-100ms
- CPU Usage: 8-15% on RPi5

**Use When:**
- Operating on weak WiFi signal
- Using cellular/mobile tethering
- Bandwidth is critical (congested network)
- Streaming over long distances
- Running multiple services on RPi5
- Testing extreme low-bandwidth scenarios

**Trade-off:** Lower image quality but significantly reduced bandwidth and CPU usage.

---

### 3. **streamer_highquality.launch.py**

**Use Case:** High-quality streaming on fast, reliable WiFi

**Launch Command:**
```bash
ros2 launch oak_web_streamer streamer_highquality.launch.py
```

**Configuration:**
- RGB: 1280×720 @ 85% quality
- Depth: 640×480 @ 80% quality (disabled by default)
- Target Bandwidth: 3-5 Mbps
- Target FPS: 30
- Latency: 100-300ms
- CPU Usage: 25-40% on RPi5

**Use When:**
- Operating on a 5 GHz WiFi network with strong signal
- Short-range operation (same building/yard)
- Detailed visual inspection is important
- Higher processor resource availability
- Running on more powerful hardware than RPi5

**Trade-off:** High image quality requires more bandwidth and CPU.

---

### 4. **streamer_dualstream.launch.py**

**Use Case:** Simultaneous RGB and Depth streaming

**Launch Command:**
```bash
ros2 launch oak_web_streamer streamer_dualstream.launch.py
```

**Configuration:**
- RGB: 640×360 @ 75% quality
- Depth: 320×240 @ 70% quality
- Both RGB and Depth **enabled**
- Target Bandwidth: 2.5-3.5 Mbps (combined)
- Target FPS: 25-30 (each stream)
- Latency: 100-250ms
- CPU Usage: 20-30% on RPi5

**Features:**
- Dashboard shows both RGB and Depth streams side-by-side
- Depth stream helps with obstacle detection
- Useful for navigation with depth awareness

**Use When:**
- Autonomous or semi-autonomous navigation
- Obstacle avoidance operations
- Depth-based features needed (3D reconstruction, distance estimation)
- Enough bandwidth available (>3 Mbps)
- Testing depth stream functionality

---

## Comparing Configurations

| Metric | Default | Low BW | High Quality | Dual Stream |
|--------|---------|--------|--------------|-------------|
| RGB Resolution | 640×360 | 320×180 | 1280×720 | 640×360 |
| RGB Quality | 75% | 60% | 85% | 75% |
| Depth Enabled | No | No | No | **Yes** |
| Est. Bandwidth | 1.5-2 Mbps | 0.8-1.2 Mbps | 3-5 Mbps | 2.5-3.5 Mbps |
| Latency | 50-200ms | 30-100ms | 100-300ms | 100-250ms |
| CPU (RPi5) | 15-25% | 8-15% | 25-40% | 20-30% |
| Best For | General use | Weak WiFi | High bandwidth | Nav + Depth |

---

## Running with Custom Parameters

You can override parameters on the command line without modifying launch files:

```bash
# Use default config but change RGB quality
ros2 launch oak_web_streamer streamer.launch.py rgb_quality:=80

# Use low-bandwidth config but enable depth
ros2 launch oak_web_streamer streamer_lowbandwidth.launch.py enable_depth:=true

# Change web server port
ros2 launch oak_web_streamer streamer.launch.py web_port:=8080

# Multiple parameter overrides
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_quality:=70 \
  rgb_width:=480 \
  rgb_height:=270 \
  enable_depth:=true
```

---

## Available Parameters

All launch files support these parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rgb_topic` | string | `/oak/rgb/image_raw` | ROS2 topic for RGB images |
| `depth_topic` | string | `/oak/stereo/image_raw` | ROS2 topic for depth images |
| `web_host` | string | `0.0.0.0` | Web server listen address |
| `web_port` | int | `5000` | Web server port |
| `rgb_quality` | int | 75 | JPEG quality 0-100 (higher = better) |
| `depth_quality` | int | 70 | Depth JPEG quality 0-100 |
| `rgb_width` | int | 640 | RGB output width in pixels |
| `rgb_height` | int | 360 | RGB output height in pixels |
| `depth_width` | int | 320 | Depth output width in pixels |
| `depth_height` | int | 240 | Depth output height in pixels |
| `enable_rgb` | bool | `true` | Enable RGB stream |
| `enable_depth` | bool | `false` | Enable Depth stream |

---

## Choosing the Right Launch File

### Decision Tree:

**Q1: What is your WiFi bandwidth?**
- **< 1 Mbps:** Use `streamer_lowbandwidth.launch.py`
- **1-3 Mbps:** Use `streamer.launch.py` (default)
- **> 3 Mbps:** Use `streamer_highquality.launch.py`

**Q2: Do you need depth information?**
- **Yes:** Use `streamer_dualstream.launch.py`
- **No:** Continue with your bandwidth choice above

**Q3: First time testing?**
- **Yes:** Use `streamer.launch.py` (default)
- **No:** Choose based on bandwidth and depth needs

---

## Troubleshooting Launch Files

### Launch file not found:
```bash
# Ensure package is built and sourced
cd ~/mowpi_ws
colcon build --packages-select oak_web_streamer
source install/setup.bash

# Verify launch files are installed
ls ~/mowpi_ws/install/oak_web_streamer/share/oak_web_streamer/launch/
```

### Cannot connect to web interface:
- Check `web_host` and `web_port` parameters
- Ensure RPi5 and client are on same network
- Check firewall settings on RPi5

### Bandwidth still too high:
- Use `streamer_lowbandwidth.launch.py`
- Manually reduce quality: `rgb_quality:=50`
- Reduce resolution: `rgb_width:=240 rgb_height:=135`

### Latency is too high:
- Reduce image quality (lower JPEG quality = faster encoding)
- Reduce resolution
- Check WiFi signal strength
- Reduce number of clients viewing streams

---

## Creating Custom Launch Files

To create your own launch file optimized for your use case:

```bash
cp launch/streamer.launch.py launch/streamer_custom.launch.py
```

Edit `streamer_custom.launch.py` and modify the parameters dict to your needs.

Example for drone footage (high quality, low resolution depth):
```python
parameters=[
    {'rgb_topic': '/oak/rgb/image_raw'},
    {'depth_topic': '/oak/stereo/image_raw'},
    {'web_host': '0.0.0.0'},
    {'web_port': 5000},
    {'rgb_quality': 90},          # High quality
    {'depth_quality': 60},         # Lower depth quality
    {'rgb_width': 960},            # Moderate resolution
    {'rgb_height': 540},
    {'depth_width': 320},
    {'depth_height': 240},
    {'enable_rgb': True},
    {'enable_depth': True},
],
```

Then launch with:
```bash
ros2 launch oak_web_streamer streamer_custom.launch.py
```

---

## Performance Tips

1. **Bandwidth optimization:**
   - Reduce JPEG quality by 5-10% increments
   - Reduce resolution to 320×180 or 480×270
   - Disable depth stream if not needed
   - Use `streamer_lowbandwidth.launch.py`

2. **Latency optimization:**
   - Use lower JPEG quality (faster encoding)
   - Reduce resolution
   - Use 5 GHz WiFi (less interference)
   - Minimize network hops

3. **CPU optimization:**
   - Reduce resolution (fewer pixels to process)
   - Use lower JPEG quality (less encoding)
   - Disable depth stream
   - Avoid running other services on RPi5

4. **Reliability:**
   - Test with `streamer.launch.py` first
   - Gradually change one parameter at a time
   - Monitor bandwidth and CPU in dashboard
   - Use strong WiFi signal (> -60 dBm)

---

## See Also

- [START_HERE.md](./START_HERE.md) - Quick start guide
- [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) - Production setup
- [TESTING_GUIDE.md](./TESTING_GUIDE.md) - Testing procedures
