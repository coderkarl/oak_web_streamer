# Ultra-Low-Latency Streamer for RPi5

## Problem Solved

The original 1-second latency was caused by:
1. **Large ROS subscription queue** - Frames piling up faster than they're processed
2. **Unnecessary overhead** - Full web server with JSON API, complex configuration
3. **No frame dropping** - Processing every frame even if older frames are waiting

## Solution: Ultra-Low-Latency Mode

### Key Optimizations

| Feature | Benefit |
|---------|---------|
| **QoS Depth=1** | Only keeps latest frame, drops all queued frames |
| **BEST_EFFORT reliability** | Don't wait for acknowledged delivery |
| **Minimal JPEG quality (Q20)** | Faster encoding |
| **Ultra-small resolution (160x90)** | 70% less data to encode |
| **Stripped-down web server** | No JSON API, minimal overhead |
| **Aggressive GC** | Prevents memory buildup |

### Expected Performance on RPi5

- **Resolution:** 160x90 pixels
- **Quality:** 20 (very low, blocky but fast)
- **Target FPS:** 10 (from OAK driver config)
- **Expected Latency:** 200-400ms (vs 1000ms without optimizations)

## Usage on RPi5

### Step 1: Kill any running streamer
```bash
killall oak_web_streamer oak_web_streamer_ultra python3 2>/dev/null || true
```

### Step 2: Launch ultra-low-latency streamer
```bash
# Minimal latency configuration
ros2 launch oak_web_streamer ultra_lowlatency.launch.py

# Or with custom parameters
ros2 launch oak_web_streamer ultra_lowlatency.launch.py \
  rgb_quality:=25 \
  rgb_width:=160 \
  rgb_height:=90
```

### Step 3: View on another device
```bash
# Point browser to RPi5's IP address
http://<rpi_ip>:5000
```

## Tuning for Your Needs

### For Maximum Latency Reduction
```bash
ros2 launch oak_web_streamer ultra_lowlatency.launch.py \
  rgb_quality:=15 \
  rgb_width:=128 \
  rgb_height:=72
```

### For Better Quality (at cost of some latency)
```bash
ros2 launch oak_web_streamer ultra_lowlatency.launch.py \
  rgb_quality:=30 \
  rgb_width:=160 \
  rgb_height:=90
```

### For Higher FPS (edit config file)
Edit `/home/karl/mowpi_ws/src/oak_web_streamer/config/oak_lowlatency.yaml`:
```yaml
/oak:
  ros__parameters:
    rgb:
      i_fps: 15.0  # Increase from 10 to 15
```

Then:
```bash
colcon build --symlink-install
source install/setup.bash
ros2 launch oak_web_streamer ultra_lowlatency.launch.py
```

## Measuring Latency

### Method 1: Visual Inspection
1. Open web stream on another device
2. Hold up a clock or phone with time display near camera
3. Compare video time to actual time
4. Time difference = latency

### Method 2: ROS Timestamps
```bash
# In one terminal, monitor timestamps
ros2 topic echo /oak/rgb/image_raw --only-n-messages 5 | grep -A1 stamp

# Calculate: current_time - header.stamp (in seconds)
```

## Architecture Comparison

### Before (Original Streamer)
```
Camera (10 FPS) 
  ↓
ROS Topic (deep queue)  ← Problem: 500-800ms buildup
  ↓
Subscription callback
  ↓
Full web server (JSON API, etc)
  ↓
MJPEG encoding/transmission
  ↓
Browser render
  ↓
Latency: 1000ms+
```

### After (Ultra-Low-Latency)
```
Camera (10 FPS)
  ↓
ROS Topic (depth=1) ← Solution: Drop old frames immediately!
  ↓
Subscription callback (only latest)
  ↓
Minimal web server
  ↓
Fast JPEG encoding (quality 20)
  ↓
Browser render
  ↓
Latency: 200-400ms
```

## Troubleshooting

### "Still seeing high latency"
1. Check WiFi signal strength (should be -50dBm or better)
2. Reduce quality further: `rgb_quality:=15`
3. Reduce resolution: `rgb_width:=128 rgb_height:=72`
4. Check for WiFi interference: `iwlist wlan0 scan | grep ESSID` (too many networks = interference)

### "Video is choppy/blocky"
- This is expected at Q20! Latency is prioritized over quality
- Increase quality if you can tolerate more latency: `rgb_quality:=35`

### "Getting disconnected frequently"
- RPi5 WiFi might be overheating or running out of CPU
- Try reducing FPS further in `oak_lowlatency.yaml`: change `i_fps: 10.0` to `i_fps: 8.0`

## Comparison: Original vs Ultra-Low-Latency

| Metric | Original | Ultra-LL |
|--------|----------|----------|
| Resolution | 320x180 | 160x90 |
| Quality | 30-40 | 20 |
| QoS Depth | 10 | 1 |
| FPS | 10 | 10 |
| Features | Full API, stats | Minimal |
| Latency | 800-1000ms | 200-400ms |
| RPi5 CPU | High | Medium |

## When to Use Each

**Use `ultra_lowlatency.launch.py`:**
- FPV driving (needs responsiveness)
- Low WiFi bandwidth
- RPi5 with limited resources

**Use `lowlatency.launch.py`:**
- Want better quality + reasonable latency
- Have good WiFi
- Not doing real-time control

**Use `streamer_lowbandwidth.launch.py`:**
- Want full features (web API, depth, stats)
- Latency not critical
- Monitoring/recording
