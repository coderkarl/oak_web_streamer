# OAK-D Web Streamer - Installation & Deployment Guide

## Quick Start (Development)

### 1. Build the Package

```bash
cd ~/mowpi_ws
colcon build --packages-select oak_web_streamer
source install/setup.bash
```

### 2. Install Dependencies

```bash
pip install flask opencv-python
```

### 3. Run the Streamer

**Default settings (recommended for most cases):**
```bash
ros2 launch oak_web_streamer streamer.launch.py
```

**Or use the quickstart script:**
```bash
bash ~/mowpi_ws/QUICKSTART_STREAMER.sh
```

### 4. Access the Web Interface

Open your browser to:
```
http://<raspberry-pi-ip>:5000
```

Find your RPi's IP:
```bash
# From RPi
hostname -I

# From another machine
ping mowpi.local  # or your hostname
ping raspberrypi.local
```

---

## Production Deployment (Auto-Start on Boot)

### Option A: Systemd Service (Recommended)

**1. Install the service file:**

```bash
# Copy service file to systemd directory (requires sudo)
sudo cp ~/mowpi_ws/oak-web-streamer.service /etc/systemd/system/

# Update the service file with your username and paths if needed
sudo nano /etc/systemd/system/oak-web-streamer.service
```

**2. Enable and start the service:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable oak-web-streamer
sudo systemctl start oak-web-streamer
```

**3. Check status:**

```bash
sudo systemctl status oak-web-streamer
sudo journalctl -u oak-web-streamer -f  # Follow logs
```

**4. Control commands:**

```bash
sudo systemctl restart oak-web-streamer
sudo systemctl stop oak-web-streamer
sudo systemctl disable oak-web-streamer  # Remove auto-start
```

### Option B: Cron Job (Simple Alternative)

Add to `crontab -e`:

```cron
# Start OAK-D streamer on reboot
@reboot sleep 10 && cd /home/pi/mowpi_ws && bash QUICKSTART_STREAMER.sh > /tmp/oak-streamer.log 2>&1 &
```

### Option C: SSH Launch Script

For manual startup via SSH:

```bash
#!/bin/bash
# launch_streamer.sh
cd ~/mowpi_ws
source install/setup.bash
ros2 launch oak_web_streamer streamer.launch.py &
echo $! > /tmp/oak-streamer.pid
echo "Streamer started with PID $(cat /tmp/oak-streamer.pid)"
```

---

## Configuration for Different Scenarios

### Scenario 1: Indoor Home Network (Recommended Setup)

```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_quality:=75 \
  rgb_width:=640 \
  rgb_height:=360
```

**Expected Performance:**
- Bandwidth: ~1.5-2 Mbps
- Latency: 100-150ms
- FPS: 25-30

### Scenario 2: Outdoor / 4G WiFi Hotspot (Low Bandwidth)

```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_quality:=60 \
  rgb_width:=320 \
  rgb_height:=180 \
  enable_depth:=false
```

**Expected Performance:**
- Bandwidth: ~0.8-1.2 Mbps
- Latency: 50-100ms
- FPS: 15-20

### Scenario 3: High-Speed LAN (Office / Competition)

```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_quality:=90 \
  rgb_width:=1280 \
  rgb_height:=720 \
  enable_depth:=true
```

**Expected Performance:**
- Bandwidth: ~3-5 Mbps
- Latency: 100-150ms
- FPS: 30

---

## Network Optimization

### WiFi Performance Tips

1. **Use 5GHz band** (less interference than 2.4GHz)
2. **Position RPi near router** (minimize walls between)
3. **Check WiFi channels**: Use non-overlapping channels (1, 6, 11 for 2.4GHz)
4. **Monitor with iperf**:
   ```bash
   # Terminal 1 (server)
   iperf3 -s
   
   # Terminal 2 (from your machine)
   iperf3 -c <rpi-ip>
   ```

5. **Adjust resolution based on available bandwidth**:
   - **>10 Mbps**: 1280×720
   - **5-10 Mbps**: 640×480
   - **2-5 Mbps**: 640×360 (default)
   - **<2 Mbps**: 320×240

### Troubleshooting Network Issues

```bash
# Check ping latency
ping -c 10 <rpi-ip>

# Check bandwidth with iperf
iperf3 -c <rpi-ip> -t 10

# Monitor WiFi signal on RPi
iwconfig wlan0

# Check for interference
sudo iw wlan0 link
```

---

## Multi-Robot Setup

To run multiple streamers on different ports:

**Terminal 1 (Robot A):**
```bash
ros2 launch oak_web_streamer streamer.launch.py web_port:=5001
```

**Terminal 2 (Robot B):**
```bash
ros2 launch oak_web_streamer streamer.launch.py web_port:=5002
```

Then access:
- Robot A: `http://<ip1>:5001`
- Robot B: `http://<ip2>:5002`

---

## Logs and Debugging

### View Real-Time Logs

```bash
# Default launch
ros2 launch oak_web_streamer streamer.launch.py

# With debug output
RCL_LOG_LEVEL=debug ros2 launch oak_web_streamer streamer.launch.py
```

### Check Node Status

```bash
# List running nodes
ros2 node list

# Get info about streamer node
ros2 node info /oak_web_streamer_node

# Monitor topics
ros2 topic list | grep oak
ros2 topic hz /oak/rgb/image_raw
```

### Systemd Service Logs

```bash
# View last 50 lines
journalctl -u oak-web-streamer -n 50

# Follow live logs
journalctl -u oak-web-streamer -f

# View all logs for today
journalctl -u oak-web-streamer --since today
```

---

## Updating the Streamer

To update after code changes:

```bash
cd ~/mowpi_ws
git pull  # or manually update files
colcon build --packages-select oak_web_streamer
source install/setup.bash
ros2 launch oak_web_streamer streamer.launch.py
```

For systemd service:
```bash
sudo systemctl restart oak-web-streamer
```

---

## Common Issues

### Issue: "Failed to start web server"
**Solution:** Port 5000 might be in use. Try a different port:
```bash
ros2 launch oak_web_streamer streamer.launch.py web_port:=8080
```

### Issue: "No video stream appears"
**Solution:** Check if OAK-D driver is running:
```bash
ros2 topic list | grep oak
ros2 topic echo /oak/rgb/image_raw --print-all-fields | head -20
```

### Issue: "High CPU usage or lag"
**Solution:** Reduce resolution and quality:
```bash
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_width:=320 rgb_height:=240 rgb_quality:=60
```

### Issue: "Cannot access from other machines"
**Solution:** Check firewall:
```bash
# Allow port through firewall
sudo ufw allow 5000
```

---

## Performance Monitoring

Create a monitoring script:

```bash
#!/bin/bash
# monitor.sh - Monitor streamer performance

echo "OAK-D Web Streamer Monitoring"
while true; do
    echo "=== $(date) ==="
    
    # Node status
    echo "Node running: $(ros2 node list | grep oak_web_streamer || echo 'NOT RUNNING')"
    
    # Topic rate
    echo -n "RGB FPS: "
    ros2 topic hz /oak/rgb/image_raw --filter "lambda m: len(m)" --window 5 2>/dev/null || echo "N/A"
    
    # CPU and memory
    echo "Top processes:"
    ps aux | grep python | grep -v grep | head -3
    
    echo ""
    sleep 10
done
```

---

## Next Steps

1. **Test the basic streamer**: Verify video feed appears and latency is acceptable
2. **Configure for your environment**: Adjust resolution/quality based on WiFi bandwidth
3. **Set up auto-start**: Use systemd service for production deployment
4. **Add robot control**: Extend the web interface to send motor commands
5. **Monitor performance**: Use scripts above to track latency and bandwidth

---

## Support

For issues or questions:
1. Check the README.md in the oak_web_streamer package
2. Review ROS2 logs: `journalctl -u oak-web-streamer -f`
3. Test network connectivity: `ping` and `iperf3`
4. Verify camera driver: `ros2 topic list | grep oak`
