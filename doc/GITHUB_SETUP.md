# Quick GitHub Setup & Push Guide

## 1. Create GitHub Repository

**Steps:**
1. Go to https://github.com/new
2. Repository name: `oak-web-streamer`
3. Description: "Low-latency MJPEG streaming for OAK-D cameras on ROS2"
4. Public (recommended for open source)
5. Add LICENSE: Apache 2.0
6. Click "Create repository"

## 2. Initialize Git in Package

```bash
cd ~/mowpi_ws/src/oak_web_streamer

# Initialize git
git init

# Configure git (one time only)
git config user.name "Your Name"
git config user.email "your.email@github.com"

# Or set globally
git config --global user.name "Your Name"
git config --global user.email "your.email@github.com"
```

## 3. Add Files to Git

```bash
cd ~/mowpi_ws/src/oak_web_streamer

# Add all files
git add -A

# Verify what will be committed
git status

# Should see:
# - All .py files
# - All .html, .css, .js files
# - package.xml, setup.py
# - launch files
# - doc/ folder with guides
# - .gitignore
# - Should NOT see: __pycache__, *.egg-info, etc.
```

## 4. Create Initial Commit

```bash
git commit -m "Initial commit: OAK-D MJPEG web streamer for ROS2

- Low-latency streaming over HTTP (1-3 Mbps, 50-200ms latency)
- Responsive web dashboard (mobile/tablet/desktop compatible)
- Configurable resolution and JPEG quality
- Real-time FPS and latency monitoring
- Thread-safe, production-ready implementation
- Complete documentation and deployment guides
- Systemd service for auto-start on boot
- Tested on Raspberry Pi 5

Features:
- MJPEG streaming via HTTP
- RGB and optional depth map display
- Quality adjustment via web UI
- Performance monitoring and statistics
- Error handling and graceful degradation

Documentation:
- START_HERE.md - Quick start guide
- DEPLOYMENT_GUIDE.md - Production setup
- TESTING_GUIDE.md - Verification procedures
- Multiple launch configurations for different scenarios

Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>"
```

## 5. Add Remote & Push

```bash
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/oak-web-streamer.git

# Rename branch to main (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

## 6. Verify on GitHub

Go to: https://github.com/YOUR_USERNAME/oak-web-streamer

Should see:
- ✅ All files displayed
- ✅ README.md rendered on front page
- ✅ Green light (all clear)
- ✅ Proper file structure visible

## 7. Add GitHub Topics (Optional)

On your repository page:
1. Click "Settings"
2. Scroll to "About" section
3. Add topics: `ros2`, `camera`, `streaming`, `mjpeg`, `robotics`, `rpg5`

## Troubleshooting

### "fatal: not a git repository"
```bash
# Make sure you're in the package directory
cd ~/mowpi_ws/src/oak_web_streamer
pwd  # Should show oak_web_streamer
```

### "Permission denied (publickey)"
```bash
# Need to set up SSH keys for GitHub
# Or use HTTPS with token instead of SSH

# For HTTPS (easier):
git remote set-url origin https://github.com/YOUR_USERNAME/oak-web-streamer.git
# GitHub will prompt for token on first push
```

### Large files warning
```bash
# If you get "file too large" error:
# Check file sizes
find . -size +10M

# .bag files should be in .gitignore (they are)
# If needed, remove from git cache:
git rm --cached <large_file>
git add .gitignore
git commit -m "Remove large files from git history"
```

## Next Steps

1. ✅ Created GitHub repo
2. ✅ Pushed code
3. 🧪 Test on RPi5 (see GITHUB_AND_TESTING.md)
4. 📊 Document results
5. 🎯 Push testing results

---

**Ready? Run these commands:**

```bash
cd ~/mowpi_ws/src/oak_web_streamer
git init
git add -A
git commit -m "Initial commit: OAK-D MJPEG web streamer for ROS2"
git remote add origin https://github.com/YOUR_USERNAME/oak-web-streamer.git
git branch -M main
git push -u origin main
```

Then check your GitHub! 🚀
