#!/bin/bash
# Quick start guide for OAK-D Web Streamer

echo "🤖 OAK-D Web Streamer - Quick Start Guide"
echo "========================================"
echo ""

# Check if workspace is sourced
if ! command -v ros2 &> /dev/null; then
    echo "❌ ROS2 not found. Sourcing workspace..."
    source ~/mowpi_ws/install/setup.bash
fi

echo "✅ Checking dependencies..."

# Check for required packages
python3 -c "import flask" 2>/dev/null || {
    echo "⚠️  Flask not found. Installing..."
    pip install flask
}

python3 -c "import cv2" 2>/dev/null || {
    echo "⚠️  OpenCV not found. Installing..."
    pip install opencv-python
}

echo "✅ Dependencies OK"
echo ""
echo "📋 Configuration Options:"
echo ""
echo "  High-quality (good network):"
echo "    ros2 launch oak_web_streamer streamer.launch.py rgb_width:=1280 rgb_height:=720 rgb_quality:=85"
echo ""
echo "  Balanced (home WiFi, recommended):"
echo "    ros2 launch oak_web_streamer streamer.launch.py"
echo ""
echo "  Low-bandwidth (slow WiFi):"
echo "    ros2 launch oak_web_streamer streamer.launch.py rgb_width:=320 rgb_height:=180 rgb_quality:=65"
echo ""
echo "  With depth map:"
echo "    ros2 launch oak_web_streamer streamer.launch.py enable_depth:=true"
echo ""
echo "🚀 Starting streamer with default settings..."
echo ""

# Find RPi IP
IP=$(hostname -I | awk '{print $1}')
echo "📡 Access at: http://$IP:5000"
echo ""

# Launch the node
source ~/mowpi_ws/install/setup.bash
ros2 launch oak_web_streamer streamer.launch.py
