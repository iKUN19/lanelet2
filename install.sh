#!/bin/bash
# Autoware Map Converter - Installation Script

echo "=========================================="
echo "  Autoware Map Converter - Installation"
echo "=========================================="
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 not found"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $PYTHON_VERSION"
echo ""

# Check pip
if ! command -v pip3 &> /dev/null; then
    echo "Error: pip3 not found"
    echo "Please install pip3"
    exit 1
fi

echo "Installing dependencies..."
echo ""

# Install core dependencies
echo "Installing core dependencies (pyproj, pyyaml)..."
pip3 install pyproj pyyaml --user

# Ask about GUI dependencies
read -p "Do you want to install GUI dependencies (PyQt5)? (y/n): " install_gui

if [[ "$install_gui" == "y" || "$install_gui" == "Y" ]]; then
    echo "Installing PyQt5..."
    pip3 install PyQt5 --user
    echo ""
    echo "GUI dependencies installed."
else
    echo "Skipping GUI dependencies."
    echo "Note: You can only use command-line tools (convert_map.py)"
fi

echo ""
echo "=========================================="
echo "  Installation Complete!"
echo "=========================================="
echo ""
echo "Quick Start:"
echo ""
echo "  # Command-line version:"
echo "  python3 convert_map.py /path/to/map_directory"
echo ""

if [[ "$install_gui" == "y" || "$install_gui" == "Y" ]]; then
    echo "  # GUI version:"
    echo "  ./run_gui.sh"
    echo "  # or"
    echo "  python3 map_converter_gui.py"
    echo ""
fi

echo "Documentation:"
echo "  README.md         - English documentation"
echo "  README_CN.md      - Chinese documentation"
echo "  docs/             - Detailed guides"
echo ""
echo "For more information, visit:"
echo "  https://github.com/yourusername/autoware-map-converter"
echo ""
