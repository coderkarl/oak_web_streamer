# Depth Image Republisher

The republisher reads raw `16UC1` depth in millimeters on the Pi and publishes
a compressed grayscale or color visualization for RViz over WiFi. Raw input avoids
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
| `output_topic` | `/oak/stereo/depth_gray/compressed` | `CompressedImage` topic; retain the `/compressed` suffix for image transport |
| `max_depth_mm` | `5000` | Grayscale mode only: positive depth range in mm; values at or above this are white |
| `colorize` | `false` | Enable the grayscale-to-rainbow depth palette |
| `color_start_mm` | `3000` | Center of the gray-to-red transition, in millimeters |
| `color_end_mm` | `10000` | Depth in millimeters at which the rainbow reaches pink |
| `compression_format` | `jpeg` | `jpeg` for low-bandwidth streaming or lossless `png` for exact colors |
| `jpeg_quality` | `75` | JPEG quality from 0 to 100; lower values generally use less bandwidth |

Depth zero (invalid or no data) is rendered black. In the color palette, valid
depths approach white from black, then blend smoothly to red over a 500 mm band
centered on `color_start_mm`. From the end of that band to `color_end_mm`,
the palette transitions through red, orange, yellow, green, blue, purple, and
pink. With the default settings:

| Depth (m) | Color |
|-----------|-------|
| 3.25 | Red |
| 4.375 | Orange |
| 5.5 | Yellow |
| 6.625 | Green |
| 7.75 | Blue |
| 8.875 | Purple |
| 10 and beyond | Pink |

Colors blend linearly between these depths, and the intermediate colors are
evenly spaced when the range changes. `color_start_mm` must exceed 250;
`color_end_mm` must be more than 250 mm beyond `color_start_mm` and at most
65535. These settings are read at startup and do not use `max_depth_mm`.
Very close valid depths can also appear black due to 8-bit quantization.

The invalid-pixel mask is restored after median filtering. JPEG is lossy, so
invalid pixels may not decode to exact black, especially near edges. Select PNG
when exact black is important; it may require more CPU or WiFi bandwidth.

For example:

```bash
ros2 launch oak_web_streamer depth_republisher.launch.py colorize:=true color_start_mm:=2000 color_end_mm:=6000 jpeg_quality:=60
```

For exact black pixels, add `compression_format:=png`. The original median
filter is applied before encoding. Image content,
resolution, frame rate, WiFi conditions and CPU load determine actual bandwidth
and latency.

## Troubleshooting

- Check that the input is being published: `ros2 topic info /oak/stereo/image_raw -v`.
- Check the output type and rate: `ros2 topic info /oak/stereo/depth_gray/compressed -v`
  and `ros2 topic hz /oak/stereo/depth_gray/compressed`.
- If the grayscale display is too dark or bright, adjust `max_depth_mm`. If WiFi is
  saturated, reduce JPEG quality or the camera's resolution or frame rate.
- Verify RViz uses the compressed topic and compatible Best Effort QoS.
