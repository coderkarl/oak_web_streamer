# RPi5 Testing Results Template

Fill this out after testing on your RPi5 and push to GitHub.

## 🧪 Test Environment

**Hardware:**
- RPi5: Yes ✓
- OAK-D Model: (e.g., OAK-D Pro)
- RAM: (e.g., 8GB)
- WiFi: 5GHz / 2.4GHz (circle one)
- Network: Indoor / Outdoor (circle one)

**Software:**
- Ubuntu Version: (e.g., 22.04)
- ROS2 Version: (e.g., Humble)
- Python Version: (e.g., 3.10)
- depthai-ros-driver version: (run `apt list --installed | grep depthai`)

## 📊 Performance Measurements

### Default Config (640×360 @ 75% quality)

```
Metric                  Measured        Expected
─────────────────────────────────────────────────
Bandwidth              ____ Mbps       1.5-2.0 Mbps
Latency                ____ ms         50-200 ms
FPS                    ____            25-30
CPU Usage              _____%          15-25%
Memory Usage           ____ MB         50-100 MB
Startup Time           ____ sec        <10 sec
```

### Low-Bandwidth Config (320×180 @ 60% quality)

```
Metric                  Measured        Expected
─────────────────────────────────────────────────
Bandwidth              ____ Mbps       0.8-1.2 Mbps
FPS                    ____            15-20
CPU Usage              _____%          10-15%
Memory Usage           ____ MB         40-70 MB
```

### High-Quality Config (1280×720 @ 85% quality)

```
Metric                  Measured        Expected
─────────────────────────────────────────────────
Bandwidth              ____ Mbps       3-5 Mbps
FPS                    ____            30
CPU Usage              _____%          20-25%
Memory Usage           ____ MB         60-100 MB
```

## ✅ Feature Testing

### Core Functionality
- [ ] Package builds without errors
- [ ] ROS2 node starts successfully
- [ ] Web server listens on port 5000
- [ ] Browser dashboard loads
- [ ] RGB video stream appears
- [ ] Video remains stable (no drops/artifacts)
- [ ] FPS counter updates regularly
- [ ] Connection status indicator works

### Web Interface
- [ ] Quality slider works (60-95%)
- [ ] RGB stream toggle works
- [ ] Depth stream toggle works (if enabled)
- [ ] Statistics panel displays data
- [ ] Dashboard responsive on mobile
- [ ] Dashboard responsive on tablet
- [ ] Dark theme displays correctly
- [ ] No JavaScript console errors

### Configuration Options
- [ ] Default parameters work
- [ ] Custom resolution parameter works
- [ ] Custom quality parameter works
- [ ] Enable/disable depth parameter works
- [ ] Multiple launch configs tested

### Error Handling
- [ ] Graceful handling when OAK-D driver stops
- [ ] Auto-reconnection when driver restarts
- [ ] Proper error messages in browser
- [ ] No node crashes observed
- [ ] Memory stable over 5+ minute test

### Production Features
- [ ] Systemd service installs correctly
- [ ] Service starts on boot
- [ ] Service auto-restarts on crash
- [ ] Logs viewable with `journalctl`
- [ ] Service can be stopped cleanly

## 🌐 Network Testing

### Local Network
- [ ] Accessible from same LAN
- [ ] Accessible from different WiFi band (5GHz vs 2.4GHz)
- [ ] Works with both browsers (Chrome, Firefox, Safari, etc.)

### Performance under Load
- [ ] Multiple concurrent browser connections
- [ ] Stable bandwidth during test
- [ ] No connection drops
- [ ] Recovery from brief WiFi interruption

### WiFi Diagnostics
```
WiFi Signal Strength:    _____ dBm
WiFi Channel:            _____
5GHz Available:          Yes / No
Interference Level:      Low / Medium / High
```

## 🐛 Issues Found

### Issue #1
**Description:** (What went wrong?)
**Steps to Reproduce:** (How to trigger it?)
**Expected Behavior:** (What should happen?)
**Actual Behavior:** (What actually happened?)
**Workaround:** (If any?)
**Severity:** Critical / Major / Minor

### Issue #2
(Add more if needed)

## 💡 Improvements & Suggestions

1. (Suggestion from testing)
2. (Another improvement idea)
3. (Performance optimization noticed)

## 📝 Notes

(Any additional observations, gotchas, or tips discovered during testing)

---

## Summary

**Overall Status:** ✅ PASS / ⚠️ MINOR ISSUES / ❌ MAJOR ISSUES

**Ready for Production:** Yes / No / Needs fixes

**Recommended Use Cases:**
- (Which scenarios work best based on your testing)

**Known Limitations:**
- (Any limitations discovered)

---

**Tested By:** (Your name)  
**Test Date:** (Date)  
**Test Duration:** (How long you tested)  
**Notes:** (Any final thoughts)

---

After completing, commit and push:
```bash
git add doc/TESTING_RESULTS_RPi5.md
git commit -m "Add RPi5 testing results"
git push
```
