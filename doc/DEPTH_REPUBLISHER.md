# Depth Image Republisher

The republisher reads raw `16UC1` depth in millimeters on the Pi and publishes
a JPEG-compressed `mono8` visualization for RViz over WiFi. Raw input avoids
decoding `compressedDepth` before encoding the display image. Use raw input
when the camera driver is on the same Pi; do not subscribe to the raw topic on
the laptop. JPEG and 8-bit scaling are lossy: this output is for viewing, not
depth measurements or navigation.

## Usage

With the driver already running:

```bash
ros2 launch oak_web_streamer depth_republisher.launch.py
```

Or launch the driver and republisher together:

```bash
ros2 launch oak_web_streamer with_depth_republisher.launch.py
```

The node can also be started with `ros2 run oak_web_streamer depth_republisher`.
After changing the package, rebuild it with
`colcon build --packages-select oak_web_streamer` and source the workspace.

## RViz on the laptop

1. Install the ROS `compressed_image_transport` plugin on the laptop.
2. Add an **Image** display and select `/oak/stereo/depth_gray/compressed`.
   This is a `sensor_msgs/msg/CompressedImage` using the standard `compressed`
   image transport, not `compressedDepth`.
3. Set QoS to **Best Effort**, **Keep Last**, depth **1**, and **Volatile**.

## Configuration

Both launch files accept these arguments:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `input_topic` | `/oak/stereo/image_raw` | Raw `16UC1` depth from the OAK driver |
| `output_topic` | `/oak/stereo/depth_gray/compressed` | JPEG `CompressedImage` topic; retain the `/compressed` suffix for image transport |
| `max_depth_mm` | `5000` | Positive depth range in mm; zero is black and values at or above the maximum are white |
| `jpeg_quality` | `75` | JPEG quality from 0 to 100; lower values generally use less bandwidth |

For example:

```bash
ros2 launch oak_web_streamer depth_republisher.launch.py max_depth_mm:=3000 jpeg_quality:=60
```

The original median filter is applied before JPEG encoding. Image content,
resolution, frame rate, WiFi conditions and CPU load determine actual bandwidth
and latency.

## Troubleshooting

- Check that the input is being published: `ros2 topic info /oak/stereo/image_raw -v`.
- Check the output type and rate: `ros2 topic info /oak/stereo/depth_gray/compressed -v`
  and `ros2 topic hz /oak/stereo/depth_gray/compressed`.
- If the display is too dark or bright, adjust `max_depth_mm`. If WiFi is
  saturated, reduce JPEG quality or the camera's resolution or frame rate.
- Verify RViz uses the compressed topic and compatible Best Effort QoS.
