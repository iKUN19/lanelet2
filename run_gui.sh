#!/bin/bash
# Autoware 地图转换工具 - GUI 启动脚本

# 脚本目录
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

echo "=========================================="
echo "  Autoware 地图转换工具 - 图形界面版"
echo "=========================================="
echo ""

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到 python3"
    echo "请安装 Python 3.8 或更高版本"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python 版本: $PYTHON_VERSION"

# 检查依赖
echo ""
echo "检查依赖..."

# 检查 PyQt5
if ! python3 -c "import PyQt5" 2>/dev/null; then
    echo "警告: 未安装 PyQt5"
    echo "正在安装 PyQt5..."
    pip3 install PyQt5 --user
fi

# 检查 pyproj
if ! python3 -c "import pyproj" 2>/dev/null; then
    echo "警告: 未安装 pyproj"
    echo "正在安装 pyproj..."
    pip3 install pyproj --user
fi

# 检查 pyyaml
if ! python3 -c "import yaml" 2>/dev/null; then
    echo "警告: 未安装 pyyaml"
    echo "正在安装 pyyaml..."
    pip3 install pyyaml --user
fi

echo "✓ 依赖检查完成"
echo ""

# 启动 GUI
echo "启动图形界面..."
cd "$SCRIPT_DIR"
python3 map_converter_gui.py

echo ""
echo "程序已退出"
