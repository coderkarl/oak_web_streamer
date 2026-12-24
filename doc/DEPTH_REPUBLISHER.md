# Depth Image Republisher

## Purpose

Converts 16-bit depth images from OAK-D to 8-bit grayscale for efficient streaming over WiFi to RViz.

**Why this helps:**
- 8-bit grayscale is ~2x smaller than 16-bit depth
- Reduces WiFi bandwidth by ~50%, leaving more capacity for critical robot operations
- Prevents RViz viewing from starving other ROS nodes on the RPi5
- Proper encoding so RViz displays it correctly as a grayscale image

## Usage

### Option 1: Depth Republisher Only
```bash
ros2 launch oak_web_streamer depth_republisher.launch.py
```

### Option 2: OAK Driver + Depth Republisher (Recommended for RPi5)
```bash
ros2 launch oak_web_streamer with_depth_republisher.launch.py
```

### Option 3: Run as standalone node
```bash
ros2 run oak_web_streamer depth_republisher
```

## In RViz

1. Add a new **Image** display
2. Set the topic to `/oak/stereo/depth_gray`
3. Configure QoS for minimal bandwidth:
   - **Reliability Policy**: `Best Effort`
   - **History Policy**: `Keep Last`
   - **Depth**: `1`
   - **Durability Policy**: `Volatile`

## Configuration

Parameters (in `with_depth_republisher.launch.py`):

| Parameter | Default | Description |
|-----------|---------|-------------|
| `input_topic` | `/oak/stereo/image_raw` | Raw 16-bit depth from OAK driver |
| `output_topic` | `/oak/stereo/depth_gray` | 8-bit grayscale republished topic |
| `max_depth_mm` | `5000` | Maximum depth in mm (beyond this is white) |

## Performance Impact

- **CPU**: ~5-8% on RPi5 (median filter + normalization)
- **Bandwidth**: ~50% reduction vs 16-bit depth
- **Latency**: <50ms (Best Effort QoS + depth=1)

## Troubleshooting

**No depth frames received:**
```bash
# Check if OAK driver is publishing
ros2 topic echo /oak/stereo/image_raw --once
```

**Depth image looks wrong (too dark/bright):**
```bash
# Adjust max_depth_mm in launch file
# Lower value = brighter (more contrast)
# Higher value = darker (less contrast)
```

**Still starving robot operations:**
- Verify RViz is using `Best Effort` + `depth=1` QoS
- Check WiFi link quality: `iwconfig wlan0 | grep -E "Link|Signal"`
- Monitor topic rates: `ros2 topic hz /oak/stereo/depth_gray`
