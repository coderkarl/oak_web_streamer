# GitHub & RPi5 Deployment Guide

## 📋 Pre-GitHub Preparation

### 1. Add .gitignore

Create `.gitignore` in the package root:

```bash
cat > /home/karl/mowpi_ws/src/oak_web_streamer/.gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# ROS2
install/
build/
devel/
*.bag

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
.AppleDouble
.LSOverride
*.pyc

# Testing
.pytest_cache/
htmlcov/

# Virtual environments
venv/
env/
EOF
```

### 2. Verify package.xml

The package.xml should be complete:

```bash
cat /home/karl/mowpi_ws/src/oak_web_streamer/package.xml
```

Expected: Proper ROS2 package metadata with all dependencies

### 3. Check README Placement

Main README should be at:
```
oak_web_streamer/README.md  ✅ (This shows up on GitHub)
```

Documentation in:
```
oak_web_streamer/doc/       ✅ (Organized sub-guides)
```

### 4. Create GitHub Repository

```bash
# Navigate to package
cd ~/mowpi_ws/src/oak_web_streamer

# Initialize git (if not already done)
git init
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Add all files
git add -A

# Initial commit
git commit -m "Initial commit: OAK-D MJPEG web streamer for ROS2

- Low-latency streaming over HTTP (1-3 Mbps, 50-200ms latency)
- Responsive web dashboard (mobile/tablet/desktop)
- Configurable resolution and JPEG quality
- Real-time FPS monitoring
- Production-ready with systemd auto-start
- Comprehensive documentation

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"

# Add remote and push
git remote add origin https://github.com/YOUR_USERNAME/oak-web-streamer.git
git branch -M main
git push -u origin main
```

## 🧪 RPi5 Testing Checklist

### Pre-Test Verification

```bash
# 1. Verify package builds
cd ~/mowpi_ws
colcon build --packages-select oak_web_streamer
# Expected: "Finished 1 package"

# 2. Check dependencies
python3 -c "import flask, cv2, rclpy; print('✅ Dependencies OK')"
# Expected: "✅ Dependencies OK"

# 3. Verify OAK-D driver
ros2 topic list | grep oak
# Expected: /oak/rgb/image_raw, /oak/stereo/image_raw, etc.
```

### Test 1: Local Network Access

**On RPi5:**
```bash
source ~/mowpi_ws/install/setup.bash
ros2 launch oak_web_streamer streamer.launch.py
```

**On another machine:**
```bash
# Find RPi IP
ping mowpi.local
# or
ping raspberrypi.local

# Open in browser
# http://192.168.x.x:5000
```

**Expected:**
- ✅ Dashboard loads
- ✅ RGB stream appears
- ✅ FPS counter updates
- ✅ Quality slider works

### Test 2: Configuration Options

```bash
# Test low-bandwidth config
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_quality:=60 \
  rgb_width:=320 \
  rgb_height:=180
# Expected: Lower quality video appears, bandwidth ~1 Mbps

# Test high-quality config
ros2 launch oak_web_streamer streamer.launch.py \
  rgb_quality:=90 \
  rgb_width:=1280 \
  rgb_height:=720
# Expected: Higher quality video, bandwidth ~3-5 Mbps

# Test with depth
ros2 launch oak_web_streamer streamer.launch.py \
  enable_depth:=true
# Expected: Depth map option appears in browser
```

### Test 3: Performance Measurement

**On RPi5 terminal 1:**
```bash
source ~/mowpi_ws/install/setup.bash
ros2 launch oak_web_streamer streamer.launch.py
```

**On RPi5 terminal 2:**
```bash
# Monitor CPU/Memory
top -p $(pgrep -f oak_web_streamer)
# Expected: 15-25% CPU, 50-100 MB memory

# Check frame rate
ros2 topic hz /oak/rgb/image_raw --filter "lambda m: len(m)" --window 10
# Expected: 20-30 Hz
```

**On another machine:**
```bash
# Measure bandwidth
curl http://<rpi-ip>:5000/stream/rgb --output /dev/null --progress-bar
# or use:
iftop -i eth0  # Monitor interface traffic

# Measure latency
# Open DevTools (F12) → Network → watch MJPEG requests
# Expected: 50-200ms per frame
```

### Test 4: Stability Test

```bash
# Run for 5 minutes
# Keep browser open and monitor
# - Does video stream continuously?
# - Does FPS counter update?
# - Any console errors?
# - CPU/memory stable?

# Expected: Stable stream, no crashes, consistent performance
```

### Test 5: Error Handling

```bash
# Test 1: Stop OAK-D driver while streaming
# Expected: Browser shows error gracefully, reconnects when driver restarts

# Test 2: Restart OAK-D driver
# Expected: Stream resumes within a few seconds

# Test 3: Kill web server
Ctrl+C on RPi5
# Expected: Browser shows connection error

# Restart
ros2 launch oak_web_streamer streamer.launch.py
# Expected: Stream resumes
```

### Test 6: Mobile Browser Test

**On phone/tablet:**
```bash
# Open browser to same URL
http://192.168.x.x:5000

# Expected:
# ✅ Dashboard renders correctly
# ✅ Video visible and responsive
# ✅ Controls work (quality slider, toggles)
# ✅ Landscape and portrait orientation work
```

### Test 7: Auto-Start Service

```bash
# Install systemd service
sudo cp ~/mowpi_ws/src/oak_web_streamer/doc/oak-web-streamer.service \
  /etc/systemd/system/

# Update paths if needed
sudo nano /etc/systemd/system/oak-web-streamer.service

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable oak-web-streamer
sudo systemctl start oak-web-streamer

# Check status
sudo systemctl status oak-web-streamer

# View logs
journalctl -u oak-web-streamer -f

# Expected:
# ✅ Service starts automatically on boot
# ✅ Logs show successful initialization
# ✅ Web interface accessible within 10 seconds
```

### Test 8: Performance Profiling

```bash
# Monitor while streaming
watch -n 1 'ps aux | grep oak_web_streamer | grep -v grep'

# Or use htop
htop -p $(pgrep -f oak_web_streamer)

# Record metrics
echo "Resolution,Quality,Bandwidth,Latency,FPS,CPU,Memory" > results.csv
# 320x180,60,1.0Mbps,80ms,15,18%,65MB >> results.csv
# ... run multiple configs and log results
```

## 📊 Expected Results Summary

### Bandwidth
- **Low-bandwidth mode** (320×180 @ 60%): 0.8-1.2 Mbps
- **Default mode** (640×360 @ 75%): 1.5-2.0 Mbps ✅ Recommended
- **High-quality mode** (1280×720 @ 85%): 3-5 Mbps

### Latency
- **Network transport**: 50-150ms
- **Encoding/decoding**: 20-50ms
- **Total**: 70-200ms typical

### CPU & Memory (RPi5)
- **CPU**: 15-25%
- **Memory**: 50-100 MB
- **Stability**: 24/7 continuous operation

### Frame Rate
- **Low-bandwidth**: 15-20 FPS
- **Default**: 25-30 FPS
- **High-quality**: 30 FPS (limited by frame rate)

## 🐛 Troubleshooting During Testing

### No Video Stream
```bash
# Check topics exist
ros2 topic list | grep oak

# Echo topic to verify data
ros2 topic echo /oak/rgb/image_raw --print-all-fields | head -5

# Check node is running
ros2 node list | grep oak_web_streamer

# Check web server port
netstat -tuln | grep 5000
# or
lsof -i :5000
```

### High CPU/Memory
```bash
# Reduce resolution
rgb_width:=320 rgb_height:=180

# Reduce JPEG quality
rgb_quality:=60

# Check for other processes
top

# Monitor with verbose logging
RCL_LOG_LEVEL=debug ros2 launch oak_web_streamer streamer.launch.py
```

### High Latency
```bash
# Check network speed
iperf3 -c <other-machine> -t 10

# Test WiFi signal
iwconfig wlan0

# Check for interference
sudo iw wlan0 link
```

### Connection Errors
```bash
# Check firewall
sudo ufw allow 5000

# Test locally first
curl http://localhost:5000

# Test from another machine
curl http://<rpi-ip>:5000
```

## 🚀 Post-Testing

After successful testing:

1. **Document Results**
   - Create TESTING_RESULTS.md with your findings
   - Note any issues and solutions
   - Add to doc/ folder

2. **Update README.md**
   - Add "Tested on RPi5" note
   - Include performance metrics you measured
   - Add any RPi5-specific instructions

3. **Push to GitHub**
   ```bash
   git add TESTING_RESULTS.md
   git commit -m "Add RPi5 testing results"
   git push
   ```

4. **Consider Adding**
   - Requirements.txt for pip packages
   - GitHub Actions CI/CD (optional)
   - Issue templates for bug reports

## 📝 GitHub Repository Structure

For optimal GitHub visibility:

```
oak-web-streamer/
├── README.md                          ← Main GitHub intro
├── LICENSE                            ← (Add Apache 2.0)
├── .gitignore                         ← Python/ROS2
├── package.xml                        ← ROS2 metadata
├── setup.py                           ← Python setup
├── oak_web_streamer/                  ← Main package
│   ├── main.py
│   ├── image_streamer.py
│   ├── web_server.py
│   └── __init__.py
├── launch/
│   └── streamer.launch.py
├── web/
│   ├── templates/index.html
│   └── static/
│       ├── css/style.css
│       └── js/app.js
└── doc/                               ← All documentation
    ├── START_HERE.md
    ├── DEPLOYMENT_GUIDE.md
    ├── TESTING_GUIDE.md
    ├── STREAMING_PLAN.md
    ├── DOCUMENTATION_INDEX.md
    ├── oak-web-streamer.service
    └── QUICKSTART_STREAMER.sh
```

## ✅ Testing Verification Checklist

- [ ] Package builds without errors
- [ ] Dependencies install cleanly
- [ ] OAK-D topics are publishing
- [ ] Web dashboard loads in browser
- [ ] Video stream appears
- [ ] FPS counter updates
- [ ] Quality slider adjusts video
- [ ] Stream toggles work (RGB/depth)
- [ ] Default config works (640×360)
- [ ] Low-bandwidth config works (320×180)
- [ ] High-quality config works (1280×720)
- [ ] Mobile browser works
- [ ] CPU usage is 15-25%
- [ ] Memory usage is 50-100 MB
- [ ] Service auto-starts on boot
- [ ] Logs show successful startup
- [ ] Error handling works (graceful degradation)
- [ ] Multiple config parameters tested
- [ ] Latency measured and acceptable
- [ ] Bandwidth measured and acceptable

---

**Next Steps:**
1. Run tests on RPi5 using above procedures
2. Document any issues/solutions
3. Create GitHub repository
4. Push code with testing results
5. Add GitHub badges to README (optional)

Good luck with testing! 🚀
