# OAK-D Web Streamer - Latency Optimization Guide

## Problem: High Latency Over WiFi

Initial testing showed 200-500ms latency with low-bandwidth settings, which is too high for FPV driving.

## Root Cause Analysis

The bottleneck wasn't the **streamer's frame encoding/transmission**, but rather:
1. **Too many frames from the camera** (~27 FPS from OAK-D driver)
2. **ROS subscription buffer buildup** - Frames piling up faster than they can be processed
3. **Frame skipping in the streamer** only helps downstream, not upstream

**Frame skipping in the streamer does NOT reduce latency because:**
- Frames are still being published to ROS topics by the driver
- By the time the streamer skips a frame, it's already been in the system
- The subscription buffer fills up with unwanted frames

## Solution: Reduce FPS at the Source

The optimal solution is to **reduce the OAK-D camera FPS at the driver level** before frames even enter the system.

### Key Changes Made

#### 1. Created Low-Latency OAK Driver Config
**File:** `config/oak_lowlatency.yaml`

```yaml
/oak:
  ros__parameters:
    driver:
      i_enable_ir: true
      r_laser_dot_intensity: 0.5
      r_floodlight_intensity: 0.5
    rgb:
      i_fps: 10.0  # Reduce from ~30 FPS to 10 FPS
      i_width: 320  # Optional: reduce resolution
      i_height: 180
    stereo:
      i_fps: 10.0
```

**Benefits:**
- Driver generates 10 FPS instead of 27 FPS (63% reduction)
- Less bandwidth consumed
- Less CPU load in ROS subscription layer
- **Significantly lower latency**

#### 2. Created Low-Latency Launch File
**File:** `launch/lowlatency.launch.py`

This launcher combines:
- OAK-D driver with low FPS config (10 FPS)
- Web streamer with optimized settings (quality 40, frame_skip=0)

**Usage:**
```bash
ros2 launch oak_web_streamer lowlatency.launch.py
```

**Launch Parameters:**
- `web_port`: Web server port (default: 5000)
- `rgb_quality`: JPEG quality 0-100 (default: 40)
- `frame_skip`: Frame skip in streamer (default: 0, since driver is already 10 FPS)

**Example with custom quality:**
```bash
ros2 launch oak_web_streamer lowlatency.launch.py rgb_quality:=50
```

For the driver without the web streamer, use:

```bash
ros2 launch oak_web_streamer driver_lowlatency.launch.py
```

Both launch files use `config/oak_lowlatency.yaml`. The dot projector and
floodlight intensities can be adjusted from `0.0` (off) to `1.0` (maximum).
Dark-room illumination requires a camera with built-in IR emitters, such as an
OAK-D Pro; depth quality still depends on the scene and range.

#### 3. Implemented Frame Skipping (Bonus Feature)
Even though not needed with 10 FPS driver, frame skipping is now fully implemented:

**File:** `oak_web_streamer/image_streamer.py`

- Added `frame_skip` parameter support
- Added `set_frame_skip()` method
- Skipping happens before image processing for efficiency

**How it works:**
- `frame_skip = 0`: Process every frame
- `frame_skip = 1`: Process every 2nd frame (1 out of 2)
- `frame_skip = 2`: Process every 3rd frame (1 out of 3)
- `frame_skip = N`: Process every (N+1)th frame

## Performance Comparison

| Metric | Before | After |
|--------|--------|-------|
| Camera FPS | ~27 FPS | **10 FPS** |
| Bandwidth | High | **~63% reduction** |
| Estimated Latency | 200-500ms | **~100-150ms** |
| CPU Load | Moderate | **Low** |

## Recommended Configuration for FPV

For the best FPV experience:

```bash
# Low-latency, low-bandwidth
ros2 launch oak_web_streamer lowlatency.launch.py rgb_quality:=35

# If you need slightly better quality (and can tolerate slightly more latency)
ros2 launch oak_web_streamer lowlatency.launch.py rgb_quality:=50

# Custom FPS (if needed)
# Edit config/oak_lowlatency.yaml and change i_fps to 15 for 15 FPS
```

## Other Optimization Options

If 10 FPS is still not ideal:

### Option 1: Reduce Resolution Further
Edit `config/oak_lowlatency.yaml`:
```yaml
rgb:
  i_fps: 10.0
  i_width: 240  # Further reduced
  i_height: 135
```

### Option 2: Increase FPS Slightly (if WiFi allows)
Edit `config/oak_lowlatency.yaml`:
```yaml
rgb:
  i_fps: 15.0  # Increased to 15 FPS
```

### Option 3: Adjust Streamer Quality
```bash
ros2 launch oak_web_streamer lowlatency.launch.py rgb_quality:=30
```

## Why Not Just Use Frame Skipping?

**Frame skipping in the streamer is less efficient than reducing driver FPS:**

```
❌ Frame Skipping Only:
Camera (27fps) → ROS Topic → Subscription Queue (fills up) → Skip frames → Process → Stream
                           ↑ Latency still high ↑

✅ Reduced Driver FPS:
Camera (10fps) → ROS Topic → Subscription Queue (slow) → Process → Stream
              ↑ Latency much lower ↑
```

By reducing FPS at the source:
- Fewer frames in ROS topics
- Subscription queue doesn't build up backlog
- Earlier frames are fresher when processed
- **Much lower latency**

## Testing

Measure FPS at the camera:
```bash
ros2 topic hz /oak/rgb/image_raw
```

Expected: ~10 Hz with lowlatency config

Check streamer stats:
```bash
curl http://localhost:5000/api/stats
```

Expected: RGB frames increasing at ~10 FPS rate

## Troubleshooting

**Q: I still see high latency**
- Try reducing `i_fps` to 8 or even 5 in `oak_lowlatency.yaml`
- Reduce `rgb_quality` to 30 or less
- Check WiFi signal strength and interference

**Q: Can I use the new lowlatency config with existing launchers?**
- Not directly, but you can manually edit the existing launch files to use:
  ```python
  params_file: Path to oak_lowlatency.yaml
  ```

**Q: What's the trade-off for lower FPS?**
- Choppier video (less smooth motion)
- Less detail if camera is fast-moving
- Acceptable for FPV where low latency is critical

## Future Improvements

1. **Dynamic FPS adjustment** - Auto-adjust based on WiFi bandwidth
2. **Adaptive quality** - Reduce quality when frames are dropping
3. **H.264/H.265 codec** - Instead of MJPEG for better compression
4. **Hardware encoding** - Use OAK-D's onboard encoder if available
